#!/usr/bin/env python3
"""从 git 历史推导每个插件条目的「最后更新时间」。

为什么要单独存一份：
    详情页原来显示的「本站整理于」读的是构建时间，每次部署都变，
    等于在说「这条昨天才核对过」。真实可信的口径是 data/plugins.yaml 里
    这一条最后一次被改动是哪天，只能从 git 历史里算。

做法：
    逐个遍历改过 data/plugins.yaml 的提交，把文件按 `- id:` 切成若干块，
    每块解析成 YAML 后丢掉 refs（内部去重台账，站点不展示，改了不算内容更新），
    再和上一个提交比。变了的 id 记这个提交的时间。

产物：
    data/entry_updated.json  {"generated": "...", "entries": {"<id>": "YYYY-MM-DD"}}
    产物要入库：构建时只读它，不跑 git（ECS / CI 可能没有完整历史）。

用法：
    python3 tools/entry_updated.py
"""

import json
import re
import subprocess
from datetime import datetime
from pathlib import Path

import yaml

# 2026-12-03 并入主站 ai-limzero-hub：本文件现在位于 tools/dsh/，比原来深一层。
ROOT = Path(__file__).resolve().parents[2]
YAML_PATH = "data/dsh/plugins.yaml"
OUT = ROOT / "data" / "dsh" / "entry_updated.json"

BLOCK_RE = re.compile(r"(?m)^- id: (.+)$")
# 不参与「条目更新」判定的字段：内部台账，不进产物
IGNORED_KEYS = {"refs"}


def git(*args: str) -> str:
    return subprocess.run(
        ["git", *args], cwd=ROOT, capture_output=True, text=True, check=True
    ).stdout


def split_blocks(text: str) -> dict[str, str]:
    """把 plugins.yaml 正文切成 {id: 块内容}。"""
    marks = list(BLOCK_RE.finditer(text))
    blocks: dict[str, str] = {}
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
        blocks[m.group(1).strip()] = text[m.start():end].strip()
    return blocks


def fingerprint(body: str) -> str:
    """块的可见内容指纹：解析 YAML、丢掉内部字段、规范化序列化。"""
    try:
        data = yaml.safe_load(body) or {}
    except yaml.YAMLError:
        return body  # 解析失败就退回原文比较，宁可多报一次更新
    # 块以 "- id:" 开头，safe_load 出来是只含一个 dict 的 list
    if isinstance(data, list) and len(data) == 1:
        data = data[0]
    if isinstance(data, dict):
        data = {k: v for k, v in data.items() if k not in IGNORED_KEYS}
    return json.dumps(data, sort_keys=True, ensure_ascii=False, default=str)


def main() -> None:
    log = git("log", "--format=%H%x09%cI", "--", YAML_PATH).strip().splitlines()
    if not log:
        raise SystemExit(f"没有找到 {YAML_PATH} 的提交历史")

    commits = [line.split("\t") for line in log]  # 新 → 旧
    commits.reverse()  # 旧 → 新，后来居上覆盖

    updated: dict[str, str] = {}
    prev: dict[str, str] = {}

    for idx, (sha, iso) in enumerate(commits):
        date = iso[:10]
        # 第一个提交是「文件刚被创建」，那一刻所有条目都算「新增」，不能当版更证据。
        # 2026-12-03 合并进主站时补的：不跳这一步，154 条会在合并当天集体变成同一个
        # 日期，「条目更新于」和 sitemap 的 lastmod 一起失真，且以后再也推不回来。
        if idx == 0:
            try:
                text = git("show", f"{sha}:{YAML_PATH}")
                prev = {pid: fingerprint(body) for pid, body in split_blocks(text).items()}
            except subprocess.CalledProcessError:
                prev = {}
            continue
        try:
            text = git("show", f"{sha}:{YAML_PATH}")
        except subprocess.CalledProcessError:
            continue  # 该提交里文件不存在，跳过
        cur = {pid: fingerprint(body) for pid, body in split_blocks(text).items()}
        for pid, fp in cur.items():
            if prev.get(pid) != fp:
                updated[pid] = date
        prev = cur

    # ── 把「工作区尚未提交的改动」也计入日期 ──
    # 2026-11-30 修：此前只读已提交历史。若在同一次提交里既改 data/plugins.yaml
    # 又重跑 build（git log 看不到本次改动），日期就会比真实改动晚一拍，
    # 「重复构建零改动」的判据也随之失效（干净跑一次 build 就漂移 46 个文件）。
    # 现在把工作区当前文件当成一个「今天」的版本参与对比：改过的条目记到今天。
    # 于是收工前先跑 entry_updated.py 再 build，工作区改动就能落到正确日期；
    # 没改的条目指纹与最后提交一致，日期保持原样，产物不会无谓变脏。
    worktree_text = (ROOT / YAML_PATH).read_text(encoding="utf-8")
    worktree = {pid: fingerprint(body) for pid, body in split_blocks(worktree_text).items()}
    today = datetime.now().astimezone().strftime("%Y-%m-%d")
    for pid, fp in worktree.items():
        if prev.get(pid) != fp:
            updated[pid] = today

    # 只保留当前仍存在的条目；历史上删掉的不写进产物。
    # 推不出日期的（历史不够、合并进来的新条目）先沿用已有产物里的日期，
    # 实在没有才退回最后一次提交日——宁可保留旧值，也不要整站一起跳。
    current = split_blocks(worktree_text)
    missing = [pid for pid in current if pid not in updated]
    if missing:
        old_entries: dict[str, str] = {}
        try:
            old_entries = (json.loads(OUT.read_text(encoding="utf-8")).get("entries") or {})
        except (OSError, ValueError):
            old_entries = {}
        fallback = commits[-1][1][:10]
        for pid in missing:
            updated[pid] = old_entries.get(pid) or fallback

    kept = {pid: updated[pid] for pid in current}
    # 2026-11-27：generated 原来每次都刷新，一份时间戳就让 entry_updated.json 每次构建
    # 都变脏（进而被提交、被部署、被重传）。现在只有 entries 真变时才更新时间，
    # 内容没变就不落盘 —— 和 build_data.py 的 write_if_changed 是同一个思路。
    text_entries = dict(sorted(kept.items()))
    prev = {}
    try:
        prev = json.loads(OUT.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        prev = {}
    if prev.get("entries") == text_entries and prev.get("generated"):
        generated = prev["generated"]
    else:
        generated = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M")
    payload = {"generated": generated, "entries": text_entries}
    text = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    try:
        unchanged = OUT.read_text(encoding="utf-8") == text
    except OSError:
        unchanged = False
    if not unchanged:
        OUT.write_text(text, encoding="utf-8")

    dates = sorted(kept.values())
    print(f"条目 {len(kept)} 个（当前站点 {len(current)} 条），时间跨度 {dates[0]} ~ {dates[-1]}")
    print(f"{'写入' if not unchanged else '未变，跳过写入'} {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
