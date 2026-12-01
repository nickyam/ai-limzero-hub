#!/usr/bin/env python3
"""
生成站点根首页 portal/index.html。

首页要展示子站的真实内容（分类构成 + 精选条目），这些数字和文案必须与数据源
保持一致，所以不手写，由本脚本从两个子站的数据渲染：

  资源   ai-limzero-hub/data/resources.yaml
  插件   dsh-plugin-hub/content/plugins/*.md + data/categories.yaml
  精选   portal/featured.yaml（只存 slug / id，文案现取）

用法：
  python3 scripts/gen_portal.py                 # 默认取同级目录的 dsh-plugin-hub
  python3 scripts/gen_portal.py --dsh-dir /path/to/dsh-plugin-hub
"""

import argparse
import re
import sys
from collections import Counter
from pathlib import Path
from urllib.parse import quote

import yaml

REPO = Path(__file__).resolve().parent.parent
DATA = REPO / "data" / "resources.yaml"
FEATURED = REPO / "portal" / "featured.yaml"
OUT = REPO / "portal" / "index.html"


# ---------- 工具 ----------

def slugify(s):
    """与 scripts/gen_resources.py 完全一致，保证分类链接能对上。"""
    s = (s or "").strip().lower()
    s = re.sub(r"\s+", "-", s)
    s = re.sub(r"[^a-z0-9一-鿿\-]", "", s)
    return s.strip("-") or "item"


def href_cat(slug):
    """站内分类链接用百分号编码（小写），与 Hugo 产物保持一致。"""
    return quote(slug, safe="").lower()


def clip(s, n):
    """压成单行并截断，尽量在标点处断开，尾巴加省略号。"""
    s = re.sub(r"\s+", " ", (s or "").strip())
    if len(s) <= n:
        return s
    cut = s[:n]
    for i in range(len(cut) - 1, max(10, len(cut) - 16), -1):
        if cut[i] in "，。；、：,;":
            return cut[:i] + "…"
    return cut + "…"


def esc(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;").replace('"', "&quot;"))


# ---------- 读取 ----------

def load_resources():
    data = yaml.safe_load(DATA.read_text(encoding="utf-8"))
    if isinstance(data, dict):
        data = data.get("items") or data.get("resources") or []
    return data


def load_plugins(dsh_dir):
    plug_dir = dsh_dir / "content" / "plugins"
    if not plug_dir.is_dir():
        sys.exit(f"找不到插件目录：{plug_dir}\n"
                 f"用 --dsh-dir 指定 dsh-plugin-hub 的位置。")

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


# ---------- 片段 ----------

def pills(counter, href_prefix):
    out = []
    for name, n in counter.most_common():
        out.append(
            f'<a class="pill" href="{href_prefix}{href_cat(slugify(name))}/">'
            f'{esc(name)}<b>{n}</b></a>'
        )
    return "\n      ".join(out)


RSVG = ('<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
        'stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        '<path d="M5 12h14M13 6l6 6-6 6"/></svg>')


def res_rows(items):
    out = []
    for x in items:
        out.append(
            f'<a class="row" href="/free/resources/{esc(x["slug"])}/">\n'
            f'          <div class="row-top">\n'
            f'            <span class="row-name">{esc(x["name"])}</span>\n'
            f'            <span class="row-tag">{esc(x.get("type", ""))}</span>\n'
            f'          </div>\n'
            f'          <p class="row-desc">{esc(clip(x.get("quota"), 62))}</p>\n'
            f'        </a>'
        )
    return "\n        ".join(out)


def plug_rows(items):
    out = []
    for p in items:
        out.append(
            f'<a class="row" href="/dsh/plugins/{esc(p["id"])}/">\n'
            f'          <div class="row-top">\n'
            f'            <span class="row-name mono">{esc(p["title"])}</span>\n'
            f'            <span class="row-tag">{esc(p["label"])}</span>\n'
            f'          </div>\n'
            f'          <p class="row-desc">{esc(clip(p["desc"], 56))}</p>\n'
            f'        </a>'
        )
    return "\n        ".join(out)


# ---------- 主流程 ----------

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
        sys.exit("精选资源为空，首页会开天窗，先修 portal/featured.yaml")

    picked_plugins = []
    for pid in featured.get("plugins") or []:
        if pid in plugins:
            picked_plugins.append(plugins[pid])
        else:
            print(f"  ⚠️  精选插件 {pid} 在 dsh 插件库里找不到，已跳过")

    res_cats = Counter(x["type"] for x in resources)
    plug_cats = Counter(p["cat"] for p in plugins.values() if p["cat"])

    # 「零门槛」这句是承诺，必须在数据成立时才输出，不能写死
    zero_gate = all(
        x.get("need_realname") == "否"
        and x.get("need_credit_card") == "否"
        and "国内可直连" in (x.get("access_note") or "")
        for x in picked
    )
    hint = ("以下条目均无需实名认证、无需绑定信用卡，中国大陆可直接访问。"
            if zero_gate else "均为厂商官方开放的免费额度，额度与有效期以官网当前规则为准。")

    tpl = (REPO / "scripts" / "portal-template.html").read_text(encoding="utf-8")
    html = (tpl
            .replace("<!--@FREE_PILLS@-->", pills(res_cats, "/free/categories/"))
            .replace("<!--@FREE_ROWS@-->", res_rows(picked))
            .replace("<!--@FREE_HINT@-->", hint)
            .replace("<!--@FREE_COUNT@-->", str(len(resources)))
            .replace("<!--@FREE_CATS@-->", str(len(res_cats)))
            .replace("<!--@DSH_PILLS@-->", pills(plug_cats, "/dsh/categories/"))
            .replace("<!--@DSH_ROWS@-->", plug_rows(picked_plugins))
            .replace("<!--@DSH_COUNT@-->", str(len(plugins)))
            .replace("<!--@DSH_CATS@-->", str(len(plug_cats))))

    OUT.write_text(html, encoding="utf-8")
    print(f"✅ {OUT.relative_to(REPO)}：{len(resources)} 条资源 / {len(res_cats)} 类，"
          f"{len(plugins)} 个插件 / {len(plug_cats)} 类，"
          f"精选 {len(picked)} + {len(picked_plugins)} 条")


if __name__ == "__main__":
    main()
