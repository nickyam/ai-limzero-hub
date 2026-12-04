#!/usr/bin/env python3
"""凌零集 · 资源 AI 复核队列与高置信决策写回。

流程：
  1. 默认模式：巡检链接，输出 JSON 复核队列（域名变更 / 403 / 超时 / 免费档状态存疑）。
  2. --record-review decisions.json：把 AI 的判定、证据、置信度写回队列，供下轮复查。
  3. --apply-decisions decisions.json：仅高置信写回 data/resources.yaml；可部署并提交。

安全边界：
  - 只允许三种动作：expire / update_url / set_field。
  - 只有 confidence=high 才会写主库；中低置信只记录，不写。
  - 默认只读；--apply-decisions 需显式传入，且工作区不干净时停止。
  - 部署失败会还原主库与生成产物；提交只 commit，不 push。

决策文件格式（decisions.json）：
{
  "decisions": [
    {
      "slug": "predibase",
      "field": "official_url",
      "url": "https://predibase.com/",
      "action": "expire",
      "confidence": "high",
      "reason": "官网已永久跳至 Rubrik，原 Predibase 免费档不再提供",
      "evidence": ["https://predibase.com/", "https://www.rubrik.com/"]
    }
  ]
}
"""
import argparse
import datetime
import json
import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor, as_completed

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from auto_expire import (  # noqa: E402
    atomic_write,
    backup_file,
    git_dirty,
    item_blocks,
    run_deploy,
    strip_proxies,
)
from check_urls import check_detail  # noqa: E402
from resource_status import inactive_reason  # noqa: E402

DEFAULT_DATA = os.path.join(ROOT, "data", "resources.yaml")
DEFAULT_OUT = os.path.join(ROOT, "reports", "ai_review_queue.json")
AUDIT_LOG = os.path.join(ROOT, "logs", "ai_review_log.jsonl")
PROXY_VARS = ("HTTP_PROXY", "HTTPS_PROXY", "http_proxy", "https_proxy", "ALL_PROXY", "all_proxy")
ALLOWED_ACTIONS = {"expire", "update_url", "set_field"}
SETTABLE_FIELDS = {
    "name", "model_name", "free_type", "quota", "validity", "need_realname",
    "need_credit_card", "openai_compatible", "access_note", "official_url",
    "rule_url", "remark", "source_id",
}


def load_data(path):
    with open(path, encoding="utf-8") as f:
        data = yaml.safe_load(f)
    if isinstance(data, dict):
        data = data.get("resources", [])
    return data or []


def item_by_slug(data):
    return {(it.get("slug") or "").strip(): it for it in data if isinstance(it, dict)}


def load_json(path, default):
    if not os.path.isfile(path):
        return default
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def write_json(path, payload):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
        f.write("\n")
    os.replace(tmp, path)


def queue_key(entry):
    return (entry.get("slug", ""), entry.get("field", ""), entry.get("url", ""))


def build_queue(data_path, timeout, delay, workers):
    data = load_data(data_path)
    active = [it for it in data if isinstance(it, dict) and not inactive_reason(it)]
    tasks = []
    for it in active:
        for key in ("official_url", "rule_url"):
            url = it.get(key)
            if url:
                tasks.append((it, key, url))

    def worker(task):
        it, key, url = task
        if delay:
            import time

            time.sleep(delay)
        try:
            detail = check_detail(url, timeout)
        except Exception:
            detail = (None, "manual", url, False, False)
        return it, key, url, *detail

    results = []
    with ThreadPoolExecutor(max_workers=max(1, workers)) as ex:
        futs = [ex.submit(worker, t) for t in tasks]
        for fut in as_completed(futs):
            results.append(fut.result())
    order = {(id(it), key, url): i for i, (it, key, url) in enumerate(tasks)}
    results.sort(key=lambda r: order.get((id(r[0]), r[1], r[2]), 99999))

    prior_payload = load_json(DEFAULT_OUT, {})
    prior = {queue_key(x): x for x in prior_payload.get("queue", []) if isinstance(x, dict)}
    today_str = datetime.date.today().isoformat()
    queue = []
    for it, key, url, code, verdict, final_url, host_changed, same in results:
        if verdict not in ("manual", "host_change"):
            continue
        if verdict == "host_change":
            why = "最终落地域名发生变化" + ("（同主域改名）" if same else "（跨主域跳转）")
            action = "update_url" if same else "expire_or_update_url"
        else:
            why = f"链接返回 {code if code is not None else '超时/网络错误'}"
            action = "review_page_and_policy"
        entry = {
            "slug": (it.get("slug") or "").strip(),
            "name": it.get("name", ""),
            "field": key,
            "url": url,
            "code": code,
            "verdict": verdict,
            "final_url": final_url,
            "host_changed": host_changed,
            "same_registrable": same,
            "why": why,
            "candidate_action": action,
            "evidence_urls": sorted({u for u in (url, final_url) if u and u.startswith(("http://", "https://"))}),
            "first_seen": today_str,
            "last_seen": today_str,
        }
        old = prior.get(queue_key(entry))
        if old:
            entry["first_seen"] = old.get("first_seen", today_str)
            if old.get("review"):
                entry["review"] = old["review"]
        queue.append(entry)
    return queue


def record_reviews(decisions_path, out_path):
    payload = load_json(decisions_path, {})
    reviews = payload.get("decisions") or []
    queue_payload = load_json(out_path, {"queue": []})
    queue = queue_payload.get("queue", [])
    by_key = {queue_key(x): x for x in queue if isinstance(x, dict)}
    reviewed_at = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
    matched = 0
    for d in reviews:
        if not isinstance(d, dict):
            continue
        key = (str(d.get("slug", "")), str(d.get("field", "")), str(d.get("url", "")))
        entry = by_key.get(key)
        if not entry:
            print(f"[ai-review] 队列里找不到待复核项，跳过记录：{key}", file=sys.stderr)
            continue
        entry["review"] = {
            "reviewed_at": reviewed_at,
            "confidence": str(d.get("confidence", "")).lower(),
            "reason": str(d.get("reason", "")),
            "evidence": d.get("evidence") or [],
            "action": d.get("action", "none"),
            "recorded_action": "applied" if str(d.get("confidence", "")).lower() == "high" else "deferred",
        }
        matched += 1
    queue_payload["queue"] = queue
    queue_payload["updated_at"] = reviewed_at
    write_json(out_path, queue_payload)
    print(f"[ai-review] 已把 {matched} 条复核结论写入队列：{out_path}")


def patch_text(text: str, decisions: list, today_str: str) -> str:
    blocks, lines = item_blocks(text)
    ranges = {slug: (start, end) for slug, start, end in blocks}
    missing = [d.get("slug") for d in decisions if d.get("slug") not in ranges]
    if missing:
        raise RuntimeError(f"resources.yaml 中找不到这些 slug：{missing}")

    for d in sorted(decisions, key=lambda x: ranges[x["slug"]][0], reverse=True):
        start, end = ranges[d["slug"]]
        block = lines[start:end]
        action = d["action"]

        if action == "expire":
            block = [
                l for l in block
                if not re.match(r"^\s+(?:status|expired_on|expired_reason)\s*:", l)
            ]
            insert_at = next(
                (i for i, l in enumerate(block) if re.match(r"^\s+slug\s*:", l)),
                1 if block else 0,
            )
            reason = str(d.get("reason") or "AI 复核判定失效").replace("\n", " ")
            block[insert_at:insert_at] = [
                "  status: expired\n",
                f'  expired_on: "{today_str}"\n',
                f"  expired_reason: {json.dumps('AI 复核高置信：' + reason, ensure_ascii=False)}\n",
            ]
        else:
            field = d.get("field")
            value = d.get("value")
            if field not in SETTABLE_FIELDS:
                raise RuntimeError(f"不允许写的字段：{field}")
            if value is None or str(value).strip() == "":
                raise RuntimeError(f"{d.get('slug')} 的 {field} 新值为空")
            pattern = re.compile(rf"^(-|  )\s*{re.escape(field)}\s*:.*$")
            replaced = False
            for i, line in enumerate(block):
                m = pattern.match(line)
                if m:
                    prefix = "- " if m.group(1) == "-" else "  "
                    block[i] = f"{prefix}{field}: {json.dumps(str(value), ensure_ascii=False)}\n"
                    replaced = True
                    break
            if not replaced:
                insert_at = next(
                    (i for i, l in enumerate(block) if re.match(r"^\s+slug\s*:", l)),
                    1 if block else 0,
                )
                block.insert(insert_at, f"  {field}: {json.dumps(str(value), ensure_ascii=False)}\n")

        lines[start:end] = block
    return "".join(lines)


def verify_decisions(data_path, decisions):
    data = load_data(data_path)
    by_slug = item_by_slug(data)
    for d in decisions:
        it = by_slug.get(d.get("slug"))
        if not it:
            raise RuntimeError(f"写入后找不到 slug：{d.get('slug')}")
        if d["action"] == "expire":
            if str(it.get("status", "")).lower() != "expired":
                raise RuntimeError(f"写入后未标 expired：{d.get('slug')}")
        else:
            if str(it.get(d.get("field"), "")) != str(d.get("value")):
                raise RuntimeError(f"写入后字段未生效：{d.get('slug')}.{d.get('field')}")


def run_commit_custom(subject: str, body_lines: list, repo: str = ROOT):
    subprocess.run(["git", "add", "-A"], cwd=repo, check=True)
    if subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=repo).returncode == 0:
        print("[ai-review] 没有 staging 变更，跳过 commit。")
        return ""
    body = "\n".join(f"- {line}" for line in body_lines)
    subprocess.run(["git", "commit", "-m", subject, "-m", body], cwd=repo, check=True)
    out = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=repo, capture_output=True, text=True, check=True)
    return out.stdout.strip()


def append_audit_log(decisions):
    now = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
    rows = []
    for d in decisions:
        rows.append({
            "reviewed_at": now,
            "slug": d.get("slug"),
            "field": d.get("field"),
            "url": d.get("url"),
            "action": d.get("action"),
            "value": d.get("value"),
            "confidence": d.get("confidence"),
            "reason": d.get("reason"),
            "evidence": d.get("evidence") or [],
        })
    os.makedirs(os.path.dirname(AUDIT_LOG), exist_ok=True)
    with open(AUDIT_LOG, "a", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def apply_decisions(decisions_path, data_path, deploy, no_commit, allow_dirty):
    strip_proxies()
    payload = load_json(decisions_path, {})
    decisions = [d for d in payload.get("decisions", []) if isinstance(d, dict)]
    high = [d for d in decisions if str(d.get("confidence", "")).lower() == "high"]
    deferred = [d for d in decisions if str(d.get("confidence", "")).lower() != "high"]
    for d in high:
        if d.get("action") not in ALLOWED_ACTIONS:
            raise SystemExit(f"[ai-review] 高置信动作不在白名单：{d.get('action')}")
        if not str(d.get("reason") or "").strip():
            raise SystemExit(f"[ai-review] 高置信决策缺 reason：{d.get('slug')}")
    print(f"[ai-review] 决策 {len(decisions)} 条：高置信 {len(high)}，留队列 {len(deferred)}。")
    if not high:
        print("[ai-review] 没有高置信动作，不写主库、不部署。")
        return

    if not allow_dirty and git_dirty():
        raise SystemExit("[ai-review] 工作区不干净，停止：避免把无关改动一起提交。")

    with open(data_path, encoding="utf-8") as f:
        original = f.read()
    bak = backup_file(data_path)
    print(f"[ai-review] 已备份原文件：{bak}")
    today_str = datetime.date.today().isoformat()

    try:
        patched = patch_text(original, high, today_str)
        # 先写到原路径再校验/部署；失败时统一回滚。
        atomic_write(data_path, patched)
        verify_decisions(data_path, high)
        print(f"[ai-review] 已写入 {len(high)} 条高置信决策。")

        audit_lines = []
        for d in high:
            if d["action"] == "expire":
                audit_lines.append(f"下架 {d['slug']}：{d.get('reason')}")
            else:
                audit_lines.append(f"更新 {d['slug']}.{d.get('field')}：{d.get('reason')}")

        if deploy:
            print("[ai-review] 开始完整部署...")
            run_deploy()
            print("[ai-review] 部署完成。")
            append_audit_log(high)
            if not no_commit:
                sha = run_commit_custom(f"AI 复核自动处理资源：{len(high)} 条", audit_lines)
                print(f"[ai-review] 已提交 {sha or '（无提交）'}；未 push。")
        else:
            append_audit_log(high)
            print("[ai-review] 未传 --deploy：仅写入主库，未部署、未提交。")
    except Exception as e:
        atomic_write(data_path, original)
        if deploy:
            for rel in ("data/resources_active.yaml", "data/portal.yaml"):
                subprocess.run(["git", "checkout", "--", rel], cwd=ROOT, capture_output=True)
        print(f"[ai-review] 失败并已回滚：{e}", file=sys.stderr)
        sys.exit(1)


def main():
    strip_proxies()
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=DEFAULT_DATA)
    ap.add_argument("--out", default=DEFAULT_OUT)
    ap.add_argument("--timeout", type=int, default=15)
    ap.add_argument("--delay", type=float, default=0.2)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--record-review", help="把 decisions.json 里的复核结论写回队列")
    ap.add_argument("--apply-decisions", help="只应用 decisions.json 里的高置信决策")
    ap.add_argument("--deploy", action="store_true", help="写入后运行完整部署（需同时 --apply-decisions）")
    ap.add_argument("--no-commit", action="store_true")
    ap.add_argument("--allow-dirty", action="store_true", help="仅测试用")
    args = ap.parse_args()

    if args.deploy and not args.apply_decisions:
        ap.error("--deploy 需要同时传 --apply-decisions")

    if args.record_review:
        record_reviews(args.record_review, args.out)
        return
    if args.apply_decisions:
        apply_decisions(args.apply_decisions, args.data, args.deploy, args.no_commit, args.allow_dirty)
        return

    queue = build_queue(args.data, args.timeout, args.delay, args.workers)
    write_json(args.out, {"generated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "queue": queue})
    print("=" * 72)
    print(f"[ai-review] 复核队列 {len(queue)} 条：{args.out}")
    for x in queue:
        reviewed = x.get("review", {}).get("confidence")
        tag = f" 已复核={reviewed}" if reviewed else ""
        print(f"  - {x['name']}（{x['slug']}.{x['field']}）{x['why']}{tag}")
        print(f"      {x['url']}" + (f" → {x['final_url']}" if x.get("host_changed") else ""))
    if not queue:
        print("[ai-review] 无新增异常。")
    print("=" * 72)


if __name__ == "__main__":
    main()
