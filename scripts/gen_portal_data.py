#!/usr/bin/env python3
"""生成门户首页所需的数据（data/portal.yaml）。

首页由 Hugo 渲染（layouts/index.html），但 DSH 插件库在另一个仓库，
Hugo 读不到；这里在构建前把两个数据源汇成一份 data/portal.yaml：

  资源   data/resources.yaml
  插件   ../dsh-plugin-hub/content/plugins/*.md + data/categories.yaml
  精选   data/featured.yaml（只存 slug / id，文案现取）

用法：
  python3 scripts/gen_portal_data.py
  python3 scripts/gen_portal_data.py --dsh-dir /path/to/dsh-plugin-hub
"""

import argparse
import re
import sys
from collections import Counter
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parent.parent
DATA = REPO / "data" / "resources.yaml"
FEATURED = REPO / "data" / "featured.yaml"
OUT = REPO / "data" / "portal.yaml"


def slugify(s):
    """与 gen_resources.py / Hugo 的分类目录名保持一致。"""
    s = (s or "").strip().lower()
    s = re.sub(r"\s+", "-", s)
    s = re.sub(r"[^a-z0-9一-鿿\-]", "", s)
    return s.strip("-") or "item"


def clip(s, n):
    s = re.sub(r"\s+", " ", (s or "").strip())
    if len(s) <= n:
        return s
    cut = s[:n]
    for i in range(len(cut) - 1, max(10, len(cut) - 16), -1):
        if cut[i] in "，。；、：,;":
            return cut[:i] + "…"
    return cut + "…"


def load_resources():
    data = yaml.safe_load(DATA.read_text(encoding="utf-8"))
    if isinstance(data, dict):
        data = data.get("items") or data.get("resources") or []
    return data or []


def load_plugins(dsh_dir):
    plug_dir = dsh_dir / "content" / "plugins"
    if not plug_dir.is_dir():
        sys.exit(f"找不到插件目录：{plug_dir}\n用 --dsh-dir 指定 dsh-plugin-hub 的位置。")

    labels = {}
    cat_file = dsh_dir / "data" / "categories.yaml"
    if cat_file.is_file():
        for c in yaml.safe_load(cat_file.read_text(encoding="utf-8")) or []:
            labels[c["id"]] = c.get("label") or c["id"]

    plugins = {}
    for f in sorted(plug_dir.glob("*.md")):
        text = f.read_text(encoding="utf-8")
        if not text.startswith("---"):
            continue
        end = text.find("\n---", 3)
        if end < 0:
            continue
        try:
            fm = yaml.safe_load(text[3:end]) or {}
        except yaml.YAMLError as e:
            print(f"  ⚠️  跳过 {f.name}：front matter 解析失败（{e}）")
            continue
        p = (fm.get("params") or {}).get("plugin") or {}
        pid = p.get("id") or f.stem
        cats = fm.get("categories") or []
        plugins[pid] = {
            "id": pid,
            "title": fm.get("title") or pid,
            "desc": fm.get("description") or p.get("summary") or "",
            "cat": cats[0] if cats else "",
            "label": labels.get(cats[0], cats[0]) if cats else "",
        }
    return plugins


def pills(counter):
    return [
        {"name": name, "slug": slugify(name), "count": n}
        for name, n in counter.most_common()
    ]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dsh-dir", default=str(REPO.parent / "dsh-plugin-hub"))
    args = ap.parse_args()
    dsh_dir = Path(args.dsh_dir).expanduser().resolve()

    resources = load_resources()
    plugins = load_plugins(dsh_dir)
    featured = yaml.safe_load(FEATURED.read_text(encoding="utf-8")) or {}

    by_slug = {x["slug"]: x for x in resources}
    picked = []
    for slug in featured.get("resources") or []:
        if slug in by_slug:
            picked.append(by_slug[slug])
        else:
            print(f"  ⚠️  精选资源 {slug} 在 data/resources.yaml 里找不到，已跳过")
    if not picked:
        sys.exit("精选资源为空，首页会开天窗，先修 data/featured.yaml")

    picked_plugins = []
    for pid in featured.get("plugins") or []:
        if pid in plugins:
            picked_plugins.append(plugins[pid])
        else:
            print(f"  ⚠️  精选插件 {pid} 在 dsh 插件库里找不到，已跳过")

    res_cats = Counter(x["type"] for x in resources)
    plug_counts = Counter(p["cat"] for p in plugins.values() if p["cat"])
    plug_labels = {p["cat"]: p["label"] for p in plugins.values() if p["cat"]}
    plug_cats = len(plug_counts)

    zero_gate = all(
        x.get("need_realname") == "否"
        and x.get("need_credit_card") == "否"
        and "国内可直连" in (x.get("access_note") or "")
        for x in picked
    )
    hint = ("以下条目均无需实名认证、无需绑定信用卡，中国大陆可直接访问。"
            if zero_gate else "均为厂商官方开放的免费额度，额度与有效期以官网当前规则为准。")

    data = {
        "free": {
            "count": len(resources),
            "cats": len(res_cats),
            "hint": hint,
            "pills": pills(res_cats),
            "rows": [
                {
                    "name": x["name"],
                    "slug": x["slug"],
                    "type": x.get("type", ""),
                    "desc": clip(x.get("quota"), 62),
                }
                for x in picked
            ],
        },
        "dsh": {
            "count": len(plugins),
            "cats": plug_cats,
            "pills": [
                {"name": plug_labels[c], "slug": c, "count": n}
                for c, n in plug_counts.most_common()
            ],
            "rows": [
                {
                    "name": p["title"],
                    "id": p["id"],
                    "label": p["label"],
                    "desc": clip(p["desc"], 56),
                }
                for p in picked_plugins
            ],
        },
    }

    OUT.write_text(
        yaml.safe_dump(data, allow_unicode=True, sort_keys=False, width=1000),
        encoding="utf-8",
    )
    print(f"✅ {OUT.relative_to(REPO)}：{len(resources)} 条资源 / {len(res_cats)} 类，"
          f"{len(plugins)} 个插件 / {plug_cats} 类，"
          f"精选 {len(picked)} + {len(picked_plugins)} 条")


if __name__ == "__main__":
    main()
