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
import json
import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parent.parent
DATA = REPO / "data" / "resources.yaml"
FEATURED = REPO / "data" / "featured.yaml"
OUT = REPO / "data" / "portal.yaml"
# 插件全量索引：门户首页只用得到精选与最近更新，但 ⌘K 全站搜索要能搜到全部 154 个。
# 单独一份，避免把 portal.yaml 撑到近千行、也避免模板为了搜索去解析首页数据。
DSH_INDEX = REPO / "data" / "dsh_index.yaml"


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
        # _index.md 是 section 首页，不是插件条目。不跳过它，插件数会永久多算 1
        # （首页写 155、/dsh/ 写 154、13 个分类相加 154，就是这个 1 造成的）。
        if f.name.startswith("_"):
            continue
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
            "date": str(fm.get("lastmod") or fm.get("date") or ""),
        }
    return plugins


def pills(counter):
    return [
        {"name": name, "slug": slugify(name), "count": n}
        for name, n in counter.most_common()
    ]


def synced_at(dsh_dir):
    """插件库自己记的 GitHub 同步时间（data/derived.json → stats.gh_synced_at）。
    取不到就返回空串，页脚只显示本站的构建日期。"""
    f = dsh_dir / "data" / "derived.json"
    if not f.is_file():
        return ""
    try:
        stats = json.loads(f.read_text(encoding="utf-8")).get("stats") or {}
    except (json.JSONDecodeError, OSError):
        return ""
    return str(stats.get("gh_synced_at") or "")[:10]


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

    # 国内可直连：首页数字之一，按 access_note 里的口径统计，不在模板里重复算
    direct = sum(1 for x in resources if "国内可直连" in (x.get("access_note") or ""))

    # 最近更新：资源按 added_on、插件按 lastmod 各取 6 条，首页再把两块和札记混排。
    # 日期统一成 YYYY-MM-DD 字符串，模板里才能用 sort 按字符串倒序。
    def day(v):
        s = str(v or "").strip()
        return s[:10] if s else ""

    res_recent = sorted(
        (x for x in resources if day(x.get("added_on"))),
        key=lambda x: day(x.get("added_on")),
        reverse=True,
    )[:6]

    plug_recent = sorted(
        (p for p in plugins.values() if day(p.get("date"))),
        key=lambda p: day(p.get("date")),
        reverse=True,
    )[:6]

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
            "direct": direct,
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
            "recent": [
                {
                    "name": x["name"],
                    "url": f"free/resources/{x['slug']}/",
                    "label": x.get("type", ""),
                    "desc": clip(x.get("quota"), 64),
                    "date": day(x.get("added_on")),
                }
                for x in res_recent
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
            "recent": [
                {
                    "name": p["title"],
                    "url": f"dsh/plugins/{p['id']}/",
                    "label": p["label"],
                    "desc": clip(p["desc"], 64),
                    "date": day(p.get("date")),
                }
                for p in plug_recent
            ],
            # 页脚「数据更新」用：插件库自己记的同步时间比构建日期更可信
            "synced": synced_at(dsh_dir),
        },
        "generated": date.today().isoformat(),
    }

    OUT.write_text(
        yaml.safe_dump(data, allow_unicode=True, sort_keys=False, width=1000),
        encoding="utf-8",
    )

    index = [
        {
            "id": p["id"],
            "title": p["title"],
            "label": p["label"],
            "desc": clip(p["desc"], 80),
        }
        for p in sorted(plugins.values(), key=lambda p: p["title"].lower())
    ]
    DSH_INDEX.write_text(
        yaml.safe_dump(index, allow_unicode=True, sort_keys=False, width=1000),
        encoding="utf-8",
    )

    print(f"✅ {OUT.relative_to(REPO)}：{len(resources)} 条资源 / {len(res_cats)} 类，"
          f"{len(plugins)} 个插件 / {plug_cats} 类，"
          f"精选 {len(picked)} + {len(picked_plugins)} 条")
    print(f"✅ {DSH_INDEX.relative_to(REPO)}：{len(index)} 个插件（供 ⌘K 全站搜索）")


if __name__ == "__main__":
    main()
