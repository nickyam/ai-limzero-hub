#!/usr/bin/env python3
"""凌零集 · AI 资源清单 · 链接失效检测（只读报告，不修改 YAML）

只检测对外可见条目的 official_url / rule_url；status=expired 或到期条目跳过。判定规则：
  - 404 / 410                -> 失效（dead）
  - 403 / 401 / 429 / 超时 / SSL / 其他 -> AI 复核队列（manual）
  - 200 但最终落地域名改变   -> AI 复核队列（host_change）
原因：很多官网对爬虫返回 403/WAF 拦截，误判为失效会误导维护；
域名改名/收购也无法靠状态码识别，必须留给 AI 读落地页判断。

用法：
  python3 scripts/check_urls.py
  python3 scripts/check_urls.py --timeout 20 --delay 0.5
"""
import argparse
import os
import sys
import time
import yaml
from concurrent.futures import ThreadPoolExecutor, as_completed

from resource_status import inactive_reason
from urllib.parse import urlparse
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

UA = "Mozilla/5.0 (compatible; LimzeroHubURLChecker/1.0)"


def _host(url: str) -> str:
    try:
        return (urlparse(url).hostname or "").lower().rstrip(".")
    except Exception:
        return ""


def _registrable(host: str) -> str:
    parts = [p for p in host.split(".") if p]
    return ".".join(parts[-2:]) if len(parts) >= 2 else host


def check_detail(url: str, timeout: int):
    """返回 code/verdict/final_url/host_changed/same_registrable。保留 check() 旧接口。"""
    req = Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    final_url = url
    try:
        with urlopen(req, timeout=timeout) as r:
            code, final_url = r.status, (getattr(r, "url", url) or url)
            verdict = "ok"
    except HTTPError as e:
        code = e.code
        verdict = "dead" if code in (404, 410) else "manual"
        final_url = getattr(e, "url", url) or url
        if not final_url.startswith(("http://", "https://")):
            geturl = getattr(e, "geturl", None)
            final_url = geturl() if callable(geturl) else url
    except (URLError, TimeoutError):
        code, verdict = None, "manual"
    except Exception:
        code, verdict = None, "manual"

    orig_host, final_host = _host(url), _host(final_url)
    host_changed = bool(orig_host and final_host and orig_host != final_host)
    same_registrable = bool(host_changed and _registrable(orig_host) == _registrable(final_host))
    if host_changed and verdict == "ok":
        verdict = "host_change"
    return code, verdict, final_url, host_changed, same_registrable


def check(url: str, timeout: int):
    """兼容旧调用：只返回 status 与 verdict。"""
    code, verdict, *_ = check_detail(url, timeout)
    return code, verdict


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    default_data = os.path.join(os.path.dirname(here), "data", "resources.yaml")
    p = argparse.ArgumentParser()
    p.add_argument("--data", default=default_data)
    p.add_argument("--timeout", type=int, default=15)
    p.add_argument("--delay", type=float, default=0.3, help="每个请求前的节奏间隔（秒），仅在串行时严格生效")
    p.add_argument("--workers", type=int, default=4, help="并发请求数")
    args = p.parse_args()

    with open(args.data, encoding="utf-8") as f:
        data = yaml.safe_load(f)
    if isinstance(data, dict):
        data = data.get("resources", [])
    data = data or []
    total_all = len(data)
    # 已隐藏条目不再消耗巡检请求；validate.py 会单独提醒到期条目待人工复核。
    data = [it for it in data if not inactive_reason(it)]
    skipped = total_all - len(data)

    tasks = []
    for it in data:
        for key in ("official_url", "rule_url"):
            u = it.get(key)
            if u:
                tasks.append((it, key, u))

    def worker(item):
        it, key, u = item
        if args.delay:
            time.sleep(args.delay)
        try:
            detail = check_detail(u, args.timeout)
        except Exception:
            detail = (None, "manual", u, False, False)
        return (it.get("name", ""), key, u, *detail)

    results = {}
    with ThreadPoolExecutor(max_workers=max(1, args.workers)) as ex:
        futs = {ex.submit(worker, t): t for t in tasks}
        for fut in as_completed(futs):
            r = fut.result()
            if r:
                results[(r[1], r[2])] = r  # key = (字段名, url)
    # 按原始顺序还原（官方链接在前、规则链接在后）
    rows = [results[(key, u)] for (_, key, u) in tasks if (key, u) in results]

    dead = [r for r in rows if r[4] == "dead"]
    manual = [r for r in rows if r[4] == "manual"]
    host_changed = [r for r in rows if r[4] == "host_change"]

    print("=" * 72)
    print(
        f"检测完成：共 {len(rows)} 个链接 | 失效 {len(dead)} | AI复核 {len(manual) + len(host_changed)}"
        + (f" | 跳过已隐藏资源 {skipped} 条" if skipped else "")
    )
    if dead:
        print("\n[失效 404/410] 建议更新规则，或在 data/resources.yaml 标 status: expired：")
        for n, k, u, c, *_ in dead:
            print(f"  - {n} ({k}): {u} -> {c}")
    if host_changed:
        print("\n[域名变更 AI 复核] 最终落地页换了域名：")
        for n, k, u, c, final, _, same in host_changed:
            scope = "同主域改名" if same else "跨主域跳转"
            print(f"  - {n} ({k}): {u} -> {final or '?'} [{scope}]")
    if manual:
        print("\n[AI 复核队列 403/429/超时/SSL] 可能是 WAF 误拦或政策变化：")
        for n, k, u, c, *_ in manual:
            print(f"  - {n} ({k}): {u} -> {c}")
    if not dead and not manual and not host_changed:
        print("全部链接正常。")
    print("=" * 72)
    sys.exit(0)


if __name__ == "__main__":
    main()
