#!/usr/bin/env python3
"""凌零集 · 资源链接巡检 / 活动到期 → 自动隐藏或下架 → 部署。

三条边界不能混：
  1. 活动/限时到期（expires_on / expires_at）只对外隐藏，不改 status、不写主库原因；
     本次若尚未隐藏，则触发一次构建部署。
  2. 官网/规则链接 404/410 要连续命中两次、且两次间隔 ≥6 小时才写
     status: expired + expired_on + expired_reason 并部署；单次命中只记证据、不下架。
     证据留在 reports/dead_link_hits.json（本地留档，不入库），链接恢复即清零。
  3. 链接 200 但免费档取消、活动结束、403/429/超时、域名变更等，产出 AI 复核队列；
     由 scripts/ai_review.py 读证据，高置信才写数据，中低置信留队列下轮复查。

默认 dry-run：不写文件、不部署、不提交。加 --apply 才执行；提交只 commit，不 push。
部署失败会还原 data/resources.yaml、生成产物与失效证据，不留半截状态。

用法：
  python3 scripts/auto_expire.py                          # 只读演练
  python3 scripts/auto_expire.py --apply                  # 写 status: expired / 记录到期触发
  python3 scripts/auto_expire.py --apply --deploy         # 写入或到期触发 + 完整部署 + 提交（不 push）
"""
import argparse
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor, as_completed

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from check_urls import check_detail  # noqa: E402  复用同一套 404/410 判定
from resource_status import expiry_info, inactive_reason, norm_status  # noqa: E402

DEFAULT_DATA = os.path.join(ROOT, "data", "resources.yaml")
DEAD_STATE = os.path.join(ROOT, "reports", "dead_link_hits.json")
PROXY_VARS = ("HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy", "ALL_PROXY", "all_proxy")
LIFECYCLE_KEYS = ("status", "expired_on", "expired_reason")
# 单次 404 可能是灰度 / CDN 回源失败 / WAF 抽风，至少隔 6 小时再命中一次才下架。
DEAD_GRACE_HOURS = 6
DEAD_GRACE_HITS = 2
DEAD_CUMULATIVE_HITS = 3
DEAD_CUMULATIVE_DAYS = 3


def strip_proxies():
    """本机代理偶发 TLS 失败；巡检与部署一律直连。"""
    for k in PROXY_VARS:
        os.environ.pop(k, None)


def load_data(path: str):
    with open(path, encoding="utf-8") as f:
        data = yaml.safe_load(f)
    if isinstance(data, dict):
        data = data.get("resources", [])
    return data or []


def generated_active_slugs(data_path: str) -> set:
    """读上一次构建产出的 active 子集，判断到期条目是否还没隐藏过。"""
    path = os.path.join(os.path.dirname(os.path.abspath(data_path)), "resources_active.yaml")
    if not os.path.isfile(path):
        return set()
    try:
        with open(path, encoding="utf-8") as f:
            data = yaml.safe_load(f)
    except Exception:
        return set()
    if isinstance(data, dict):
        data = data.get("resources", [])
    return {(it.get("slug") or "") for it in (data or []) if isinstance(it, dict)}


def git_dirty(repo: str = ROOT) -> bool:
    p = subprocess.run(["git", "status", "--porcelain"], cwd=repo, capture_output=True, text=True)
    return bool(p.stdout.strip())


def atomic_write(path: str, text: str):
    tmp = path + ".auto-expire.tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(tmp, path)


def backup_file(path: str) -> str:
    d = tempfile.mkdtemp(prefix="limzero-auto-expire-")
    dst = os.path.join(d, os.path.basename(path))
    shutil.copy2(path, dst)
    return dst


def item_blocks(text: str):
    """定位 resources.yaml 里每个顶层条目；返回 [(slug, start, end)]。"""
    lines = text.splitlines(keepends=True)
    starts = [i for i, l in enumerate(lines) if re.match(r"^-\s+name\s*:", l)]
    out = []
    for idx, start in enumerate(starts):
        end = starts[idx + 1] if idx + 1 < len(starts) else len(lines)
        block = "".join(lines[start:end])
        m = re.search(
            r"^\s*slug\s*:\s*(?:\"([^\"]+)\"|'([^']+)'|([^\s#]+))\s*(?:#.*)?$",
            block,
            re.MULTILINE,
        )
        slug = next((g for g in m.groups() if g), "") if m else ""
        if slug:
            out.append((slug, start, end))
    return out, lines


def _iso(dt: datetime.datetime) -> str:
    return dt.astimezone(datetime.timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def _parse_iso(raw: str):
    try:
        s = str(raw or "").strip()
        s = s[:-1] + "+00:00" if s.endswith("Z") else s
        dt = datetime.datetime.fromisoformat(s)
        return dt if dt.tzinfo else dt.replace(tzinfo=datetime.timezone.utc)
    except (ValueError, TypeError):
        return None


def dead_hit_key(slug: str, key: str, url: str) -> str:
    return f"{slug}|{key}|{url}"


def load_dead_state(path: str = DEAD_STATE):
    """404 证据：本地留档，不入库。格式坏掉就当空，绝不因此误下架。"""
    if not os.path.isfile(path):
        return {"version": 1, "hits": {}}
    try:
        with open(path, encoding="utf-8") as f:
            obj = json.load(f)
        hits = obj.get("hits", {}) if isinstance(obj, dict) else {}
        if isinstance(hits, dict):
            return {"version": 1, "hits": hits}
    except (OSError, ValueError):
        pass
    return {"version": 1, "hits": {}}


def update_dead_state(state: dict, dead_results: list, now_dt: datetime.datetime):
    """把本轮 404/410 命中和历史证据合并。

    返回 (new_state, confirmed_by_slug, pending)：
      confirmed：连续命中 ≥2 次且首末间隔 ≥6 小时（或累计 3 次且跨 ≥3 天）才允许下架；
      pending：只命中 1 次 / 间隔不够，只告警留证，不写主库。
      本轮不再 404 的链接直接清证据（恢复即重置）。
    """
    old_hits = state.get("hits", {}) if isinstance(state, dict) else {}
    hits = {}
    confirmed = {}
    pending = []
    now = _iso(now_dt)

    for r in dead_results:
        it, key, url = r[0], r[1], r[2]
        code = r[3] if len(r) > 3 else None
        slug = (it.get("slug") or "").strip() if isinstance(it, dict) else ""
        if not slug:
            continue
        k = dead_hit_key(slug, key, url)
        rec = old_hits.get(k)
        if not isinstance(rec, dict):
            rec = {"hits": 1, "first_seen": now, "last_seen": now, "codes": []}
        else:
            rec = dict(rec)
            last = _parse_iso(rec.get("last_seen"))
            # 同一天反复手动跑不能刷次数：只有距上次计数 ≥6 小时才 +1。
            if last and (now_dt - last).total_seconds() >= DEAD_GRACE_HOURS * 3600:
                rec["hits"] = int(rec.get("hits") or 0) + 1
                rec["last_seen"] = now
            rec.setdefault("first_seen", now)
        codes = rec.get("codes")
        codes = list(codes) if isinstance(codes, list) else []
        if code is not None and (not codes or codes[-1] != code):
            codes.append(code)
        rec["codes"] = codes[-8:]
        hits[k] = rec

        count = int(rec.get("hits") or 0)
        first = _parse_iso(rec.get("first_seen"))
        span_hours = (now_dt - first).total_seconds() / 3600 if first else 0
        span_days = span_hours / 24
        ok_repeat = count >= DEAD_GRACE_HITS and span_hours >= DEAD_GRACE_HOURS
        ok_cumulative = count >= DEAD_CUMULATIVE_HITS and span_days >= DEAD_CUMULATIVE_DAYS
        entry = (slug, key, url, code, count, round(span_hours, 1))
        if ok_repeat or ok_cumulative:
            confirmed.setdefault(slug, []).append((key, url, code))
        else:
            pending.append(entry)

    new_state = {"version": 1, "hits": hits}
    return new_state, confirmed, pending


def save_dead_state(path: str, state: dict):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    atomic_write(path, json.dumps(state, ensure_ascii=False, indent=2, sort_keys=True) + "\n")


def patch_text(text: str, dead_by_slug: dict, today_str: str) -> str:
    """按条目写入 status/expired_on/expired_reason，保持其余内容与注释不动。"""
    blocks, lines = item_blocks(text)
    ranges = {slug: (start, end) for slug, start, end in blocks}
    missing = [s for s in dead_by_slug if s not in ranges]
    if missing:
        raise RuntimeError(f"resources.yaml 中找不到这些 slug 的条目：{missing}")

    for slug, reasons in sorted(dead_by_slug.items(), key=lambda kv: ranges[kv[0]][0], reverse=True):
        start, end = ranges[slug]
        block = [l for l in lines[start:end] if not re.match(r"^\s+(?:status|expired_on|expired_reason)\s*:", l)]

        insert_at = next(
            (i for i, l in enumerate(block) if re.match(r"^\s+slug\s*:", l)),
            None,
        )
        if insert_at is None:
            insert_at = 1 if block else 0

        detail = "；".join(f"{key}={url} → {code}" for key, url, code in reasons)
        new_lines = [
            "  status: expired\n",
            f'  expired_on: "{today_str}"\n',
            f'  expired_reason: "链接巡检判定 404/410：{detail}"\n',
        ]
        block[insert_at:insert_at] = new_lines
        lines[start:end] = block

    return "".join(lines)


def patch_checked_on(text: str, slugs: list, today_str: str) -> str:
    """给链接全部正常的条目写入 checked_on，显示“最后核验”。"""
    blocks, lines = item_blocks(text)
    ranges = {slug: (start, end) for slug, start, end in blocks}
    missing = [s for s in slugs if s not in ranges]
    if missing:
        raise RuntimeError(f"resources.yaml 中找不到这些 slug：{missing}")
    for slug in sorted(slugs, key=lambda s: ranges[s][0], reverse=True):
        start, end = ranges[slug]
        block = [l for l in lines[start:end] if not re.match(r"^\s+checked_on\s*:", l)]
        insert_at = next(
            (i for i, l in enumerate(block) if re.match(r"^\s+slug\s*:", l)),
            None,
        )
        insert_at = (insert_at + 1) if insert_at is not None else (1 if block else 0)
        block.insert(insert_at, f'  checked_on: "{today_str}"\n')
        lines[start:end] = block
    return "".join(lines)


def run_deploy(repo: str = ROOT):
    env = os.environ.copy()
    for k in PROXY_VARS:
        env.pop(k, None)
    subprocess.run(["bash", "deploy/deploy.sh"], cwd=repo, env=env, check=True)


def run_commit(dead_slugs: list, date_slugs: list, checked_slugs: list, repo: str = ROOT):
    subprocess.run(["git", "add", "-A"], cwd=repo, check=True)
    if subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=repo).returncode == 0:
        print("[auto-expire] 没有 staging 变更，跳过 commit。")
        return ""
    parts = []
    if dead_slugs:
        parts.append(f"链接失效下架 {len(dead_slugs)} 条")
    if date_slugs:
        parts.append(f"活动到期隐藏 {len(date_slugs)} 条")
    if checked_slugs:
        parts.append(f"更新核验日期 {len(checked_slugs)} 条")
    subject = "自动处理资源：" + "、".join(parts) if parts else "自动处理资源"
    body = ""
    if dead_slugs:
        body += "[链接 404/410 → status: expired]\n" + "\n".join(f"- {s}" for s in dead_slugs)
    if date_slugs:
        body += ("\n\n" if body else "") + "[到期 → 对外隐藏]\n" + "\n".join(f"- {s}" for s in date_slugs)
    if checked_slugs:
        body += ("\n\n" if body else "") + "[checked_on → 最后核验]\n" + "\n".join(f"- {s}" for s in checked_slugs)
    subprocess.run(["git", "commit", "-m", subject, "-m", body], cwd=repo, check=True)
    out = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=repo, capture_output=True, text=True, check=True)
    return out.stdout.strip()


def main():
    strip_proxies()

    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=DEFAULT_DATA)
    ap.add_argument("--timeout", type=int, default=15)
    ap.add_argument("--delay", type=float, default=0.2)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--apply", action="store_true", help="真正写入 status: expired；默认只演练")
    ap.add_argument("--deploy", action="store_true", help="有变更时运行完整部署（需同时 --apply）")
    ap.add_argument("--no-commit", action="store_true", help="部署成功后不 commit")
    ap.add_argument("--allow-dirty", action="store_true", help="允许工作区不干净（仅测试用）")
    args = ap.parse_args()

    if args.deploy and not args.apply:
        ap.error("--deploy 需要同时传 --apply")

    data = load_data(args.data)
    active = [it for it in data if isinstance(it, dict) and not inactive_reason(it)]
    skipped = len(data) - len(active)

    tasks = []
    for it in active:
        for key in ("official_url", "rule_url"):
            url = it.get(key)
            if url:
                tasks.append((it, key, url))

    def worker(task):
        it, key, url = task
        if args.delay:
            import time

            time.sleep(args.delay)
        try:
            detail = check_detail(url, args.timeout)
        except Exception:
            detail = (None, "manual", url, False, False)
        return it, key, url, *detail

    results = []
    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as ex:
        futs = [ex.submit(worker, t) for t in tasks]
        for fut in as_completed(futs):
            results.append(fut.result())

    # 按主库顺序还原，方便人工核对报告
    order = {(id(it), key, url): i for i, (it, key, url) in enumerate(tasks)}
    results.sort(key=lambda r: order.get((id(r[0]), r[1], r[2]), 99999))

    dead = [r for r in results if r[4] == "dead"]
    manual = [r for r in results if r[4] in ("manual", "host_change")]

    now_dt = datetime.datetime.now(datetime.timezone.utc)
    old_state = load_dead_state(DEAD_STATE)
    dead_state, confirmed_by_slug, pending_dead = update_dead_state(old_state, dead, now_dt)
    state_changed = json.dumps(dead_state, sort_keys=True) != json.dumps(old_state, sort_keys=True)

    today = datetime.date.today()
    # checked_on：链接全部正常的条目，缺失或超过 30 天未核验时刷新一次。
    verdicts_by_slug = {}
    for it, _, _, _, verdict, *_ in results:
        slug = (it.get("slug") or "").strip()
        if slug:
            verdicts_by_slug.setdefault(slug, []).append(verdict)
    ok_slugs = {s for s, vs in verdicts_by_slug.items() if vs and all(v == "ok" for v in vs)}
    stale_cutoff = today - datetime.timedelta(days=30)
    stale_checked = []
    for it in active:
        slug = (it.get("slug") or "").strip()
        if slug not in ok_slugs:
            continue
        raw = str(it.get("checked_on") or "").strip()
        stale = True
        if raw:
            try:
                stale = datetime.date.fromisoformat(raw[:10]) < stale_cutoff
            except ValueError:
                stale = True
        if stale:
            stale_checked.append(slug)

    dead_by_slug = confirmed_by_slug
    for it, key, url, code, *_ in dead:
        if not (it.get("slug") or "").strip():
            print(f"[auto-expire] 跳过无 slug 条目：{it.get('name', '')} ({key}={url})", file=sys.stderr)

    # 活动/限时到期按 expires_on / expires_at 处理：只隐藏、不改 status、不写 expired_reason。
    gen_slugs = generated_active_slugs(args.data)
    date_expired = []
    for it in data:
        if not isinstance(it, dict) or norm_status(it) == "expired":
            continue
        for info in expiry_info(it):
            if info["hidden"]:
                date_expired.append(
                    {
                        "slug": (it.get("slug") or "").strip(),
                        "name": it.get("name", ""),
                        "date": info["value"],
                        "kind": info["kind"],
                    }
                )
    newly_date_expired = [x for x in date_expired if x["slug"] in gen_slugs]

    print("=" * 72)
    print(
        f"[auto-expire] 巡检 {len(results)} 个链接 | 404/410 命中 {len(dead)}（达门槛 {len(dead_by_slug)}） | "
        f"AI复核 {len(manual)} | 到期 {len(date_expired)} | 待刷新核验 {len(stale_checked)} | 跳过已隐藏 {skipped} 条"
    )
    if dead_by_slug:
        print("\n[链接失效 404/410 → 连续命中达门槛，status: expired]")
        for slug, reasons in dead_by_slug.items():
            name = next((it.get("name", "") for it in active if it.get("slug") == slug), slug)
            print(f"  - {name}（{slug}）")
            for key, url, code in reasons:
                print(f"      {key}: {url} → {code}")
    if pending_dead:
        print("\n[404/410 待复核宽限：单次命中只留证，不下架]")
        for slug, key, url, code, count, span_hours in pending_dead:
            name = next((it.get("name", "") for it in active if it.get("slug") == slug), slug)
            print(
                f"  - {name}（{slug}）{key}: {url} → {code}；"
                f"累计 {count} 次 / 跨 {span_hours}h（需 ≥2 次且间隔 ≥6h，或 ≥3 次且跨 ≥3 天）"
            )
    if date_expired:
        print("\n[活动/限时到期 → 只对外隐藏，不改 status]")
        for x in date_expired:
            state = "本次需部署隐藏" if x in newly_date_expired else "已隐藏"
            print(f"  - {x['name']}（{x['slug']}）{x['kind']}={x['date']}：{state}")
    if manual:
        print("\n[AI 复核队列：域名变更 / 403 / 超时 / 免费档状态存疑]")
        for it, key, url, code, verdict, final_url, host_changed, same in manual:
            tail = f" → {final_url}" if host_changed else ""
            scope = " 同主域" if same else (" 跨主域" if host_changed else "")
            print(f"  - {it.get('name', '')} ({key}): {url} → {code}{tail}{scope} [{verdict}]")
    if not dead and not manual and not date_expired and not stale_checked:
        print("全部链接正常，无新增异常。")

    action_count = len(dead_by_slug) + len(newly_date_expired) + len(stale_checked)
    if not action_count:
        if args.apply and state_changed:
            save_dead_state(DEAD_STATE, dead_state)
            print("[auto-expire] 已记录 404/410 命中证据（未达门槛，不改数据、不部署）。")
        else:
            print("[auto-expire] 无新增链接失效、到期隐藏或核验刷新，不写入、不部署。")
        print("=" * 72)
        return

    mode = "APPLY" if args.apply else "DRY-RUN"
    print(
        f"\n[auto-expire] 模式：{mode}；达门槛失效 {len(dead_by_slug)} 条，"
        f"新增到期隐藏 {len(newly_date_expired)} 条，刷新核验 {len(stale_checked)} 条。"
    )

    if not args.apply:
        print("[auto-expire] 演练结束：未写文件、未部署、未提交。")
        print("=" * 72)
        return

    if not args.allow_dirty and git_dirty():
        print("[auto-expire] 工作区不干净，停止：先处理已有改动，避免误提交。", file=sys.stderr)
        sys.exit(1)

    today_str = today.isoformat()
    with open(args.data, encoding="utf-8") as f:
        original = f.read()
    bak = backup_file(args.data)
    print(f"[auto-expire] 已备份原文件：{bak}")

    state_existed = os.path.isfile(DEAD_STATE)
    state_original = None
    if state_existed:
        with open(DEAD_STATE, encoding="utf-8") as f:
            state_original = f.read()
    if state_changed:
        save_dead_state(DEAD_STATE, dead_state)

    try:
        patched = original
        if dead_by_slug:
            patched = patch_text(patched, dead_by_slug, today_str)
        if stale_checked:
            patched = patch_checked_on(patched, stale_checked, today_str)
        check_data = yaml.safe_load(patched)
        if isinstance(check_data, dict):
            check_data = check_data.get("resources", [])
        check_by_slug = {(it.get("slug") or ""): it for it in (check_data or []) if isinstance(it, dict)}
        missing_dead = [s for s in dead_by_slug if str(check_by_slug.get(s, {}).get("status", "")).lower() != "expired"]
        if missing_dead:
            raise RuntimeError(f"写入后校验失败，未标记 expired：{missing_dead}")
        missing_checked = [s for s in stale_checked if str(check_by_slug.get(s, {}).get("checked_on", "")) != today_str]
        if missing_checked:
            raise RuntimeError(f"写入后校验失败，未更新 checked_on：{missing_checked}")
        atomic_write(args.data, patched)
        if dead_by_slug:
            print(f"[auto-expire] 已写入 {len(dead_by_slug)} 条 status: expired（{today_str}）。")
        if stale_checked:
            print(f"[auto-expire] 已刷新 {len(stale_checked)} 条 checked_on（{today_str}）。")

        if args.deploy:
            print("[auto-expire] 开始完整部署...")
            run_deploy()
            print("[auto-expire] 部署完成。")
            if not args.no_commit:
                sha = run_commit(
                    list(dead_by_slug.keys()),
                    [x["slug"] for x in newly_date_expired],
                    stale_checked,
                )
                print(f"[auto-expire] 已提交 {sha or '（无提交）'}；未 push。")
        else:
            print("[auto-expire] 未传 --deploy：未部署，到期隐藏尚未上线。")
    except Exception as e:
        atomic_write(args.data, original)
        if state_changed:
            if state_original is not None:
                atomic_write(DEAD_STATE, state_original)
            elif os.path.isfile(DEAD_STATE):
                os.remove(DEAD_STATE)
        if args.deploy:
            # 部署可能在生成阶段已改过这些产物；用干净版本还原。
            for rel in ("data/resources_active.yaml", "data/portal.yaml"):
                subprocess.run(["git", "checkout", "--", rel], cwd=ROOT, capture_output=True)
        print(f"[auto-expire] 失败并已回滚：{e}", file=sys.stderr)
        sys.exit(1)

    print("=" * 72)


if __name__ == "__main__":
    main()
