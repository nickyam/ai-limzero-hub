#!/usr/bin/env python3
"""
生成笔记栏目（/blog/）：文章页、列表页、sitemap。

数据来源：
  portal/blog/posts.yaml        文章元数据（顺序无关，按 date 倒序出列表）
  portal/blog/posts/<slug>.md   正文（只支持一个很小的 Markdown 子集，见下）

产物：
  portal/blog/<slug>/index.html
  portal/blog/index.html
  portal/blog/sitemap.xml

为什么不用 Hugo：/blog/ 挂在域名根下，Hugo 站整站占着 /free/ 前缀，
把文章塞进 Hugo 会被带成 /free/blog/。这里用「模板 + 生成器」把
子集渲染成静态页，产物随 portal/ 目录一起 rsync，部署链路不变。

Markdown 子集（够写笔记就行，多一条就多一处 bug）：
  ## / ###      小标题
  -             无序列表
  1.            有序列表
  >             引用
  |a|b| + |---| 表格
  ---           分隔线
  空行          分段
  行内：**粗体**、`代码`、[文字](链接)
不支持内嵌 HTML —— 文本先做转义再套格式，页面里不会出现来路不明的标签。

用法：
  python3 scripts/gen_blog.py
"""

import html
import json
import re
import sys
from datetime import date
from pathlib import Path
from urllib.parse import quote

import yaml

REPO = Path(__file__).resolve().parent.parent
BLOG = REPO / "portal" / "blog"
POSTS_DIR = BLOG / "posts"
META = BLOG / "posts.yaml"
CSS = REPO / "scripts" / "blog.css"
TPL_POST = REPO / "scripts" / "blog-post-template.html"
TPL_INDEX = REPO / "scripts" / "blog-index-template.html"
TPL_TAG = REPO / "scripts" / "blog-tag-template.html"
SITE = "https://ai.limzero.com"


# ---------- 行内格式 ----------

def inline(text):
    """先转义再套行内格式，顺序不能反：反了就等于给原始 HTML 开后门。"""
    s = html.escape(text, quote=False)

    def link(m):
        label, url = m.group(1), m.group(2)
        url_attr = html.escape(url, quote=True)
        return f'<a href="{url_attr}">{label}</a>'

    s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    return s


def split_row(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


# ---------- 块级渲染 ----------

def render_md(md):
    lines = md.replace("\r\n", "\n").split("\n")
    out, i, n = [], 0, len(lines)

    def is_table_start(k):
        return (k + 1 < n and lines[k].lstrip().startswith("|")
                and re.match(r"^\s*\|[\s:|-]+\|\s*$", lines[k + 1] or ""))

    while i < n:
        line = lines[i]
        s = line.strip()

        if not s:
            i += 1
            continue

        if s.startswith("### "):
            out.append(f"<h3>{inline(s[4:])}</h3>")
            i += 1
            continue

        if s.startswith("## "):
            out.append(f"<h2>{inline(s[3:])}</h2>")
            i += 1
            continue

        if re.fullmatch(r"(-{3,}|\*{3,})", s):
            out.append("<hr>")
            i += 1
            continue

        if is_table_start(i):
            head = split_row(lines[i])
            i += 2
            rows = []
            while i < n and lines[i].lstrip().startswith("|"):
                rows.append(split_row(lines[i]))
                i += 1
            thead = "".join(f"<th>{inline(c)}</th>" for c in head)
            tbody = "".join(
                "<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>"
                for r in rows
            )
            out.append(f"<table><thead><tr>{thead}</tr></thead><tbody>{tbody}</tbody></table>")
            continue

        if s.startswith("> "):
            buf = []
            while i < n and lines[i].strip().startswith(">"):
                buf.append(lines[i].strip()[1:].strip())
                i += 1
            out.append("<blockquote>" + "".join(f"<p>{inline(b)}</p>" for b in buf if b) + "</blockquote>")
            continue

        if re.match(r"^[-*] ", s):
            buf = []
            while i < n and re.match(r"^[-*] ", lines[i].strip()):
                buf.append(lines[i].strip()[2:])
                i += 1
            out.append("<ul>" + "".join(f"<li>{inline(b)}</li>" for b in buf) + "</ul>")
            continue

        if re.match(r"^\d+\. ", s):
            buf = []
            while i < n and re.match(r"^\d+\. ", lines[i].strip()):
                buf.append(re.sub(r"^\d+\. ", "", lines[i].strip()))
                i += 1
            out.append("<ol>" + "".join(f"<li>{inline(b)}</li>" for b in buf) + "</ol>")
            continue

        buf = []
        while i < n and lines[i].strip() and not re.match(
            r"^(#{2,3} |[-*] |\d+\. |> |\|)", lines[i].strip()
        ) and not re.fullmatch(r"(-{3,}|\*{3,})", lines[i].strip()):
            buf.append(lines[i].strip())
            i += 1
        out.append("<p>" + inline(" ".join(buf)) + "</p>")

    return "\n".join(out)


# ---------- 工具 ----------

def reading_minutes(md):
    text = re.sub(r"[#>*`|\-]", "", md)
    cjk = len(re.findall(r"[\u4e00-\u9fff]", text))
    words = len(re.findall(r"[A-Za-z]+", text))
    return max(1, round(cjk / 400 + words / 220))


def fmt_date(d):
    if isinstance(d, date):
        return f"{d.year} 年 {d.month} 月 {d.day} 日"
    return str(d)


def iso(d):
    return d.isoformat() if isinstance(d, date) else str(d)


def esc(s):
    return html.escape(str(s), quote=True)


def tag_slug(t):
    """标签 → 目录名。与 scripts/gen_portal.py 的 slugify 保持同一套规则，
    这样 /free/categories/大模型api/ 和 /blog/tags/大模型/ 的写法才一致。"""
    s = (t or "").strip().lower()
    s = re.sub(r"\s+", "-", s)
    s = re.sub(r"[^a-z0-9一-鿿\-]", "", s)
    return s.strip("-") or "tag"


def tag_href(slug):
    """站内链接用百分号编码（小写），与 Hugo 产物里的中文分类链接一致。"""
    return "/blog/tags/" + quote(slug, safe="").lower() + "/"


# ---------- 主流程 ----------

def main():
    if not META.is_file():
        sys.exit(f"缺少 {META.relative_to(REPO)}")

    meta = yaml.safe_load(META.read_text(encoding="utf-8")) or {}
    posts = [p for p in (meta.get("posts") or []) if not p.get("draft")]

    css = CSS.read_text(encoding="utf-8")
    tpl_post = TPL_POST.read_text(encoding="utf-8")
    tpl_index = TPL_INDEX.read_text(encoding="utf-8")

    built = []
    for p in posts:
        slug = p["slug"]
        md_file = POSTS_DIR / f"{slug}.md"
        if not md_file.is_file():
            sys.exit(f"文章 {slug} 的正文不存在：{md_file.relative_to(REPO)}")

        md = md_file.read_text(encoding="utf-8")
        body = render_md(md)
        url = f"{SITE}/blog/{slug}/"
        d = p.get("date")

        meta_bits = [f'<span>{fmt_date(d)}</span>',
                     f'<span class="dot">·</span><span>约 {reading_minutes(md)} 分钟</span>']
        for t in p.get("tags") or []:
            meta_bits.append(f'<a class="tag" href="{tag_href(tag_slug(t))}">{esc(t)}</a>')

        jsonld = (
            '<script type="application/ld+json">'
            '{"@context":"https://schema.org","@type":"BlogPosting",'
            f'"headline":{json.dumps(p["title"], ensure_ascii=False)},'
            f'"description":{json.dumps(p.get("summary", ""), ensure_ascii=False)},'
            f'"datePublished":"{iso(d)}","dateModified":"{iso(p.get("checked") or d)}",'
            f'"mainEntityOfPage":"{url}","url":"{url}",'
            '"publisher":{"@type":"Organization","name":"凌零集"}}'
            "</script>"
        )

        page = (tpl_post
                .replace("<!--@CSS@-->", css)
                .replace("<!--@TITLE@-->", esc(f'{p["title"]} · 凌零集'))
                .replace("<!--@H1@-->", esc(p["title"]))
                .replace("<!--@DESC@-->", esc(p.get("summary", "")))
                .replace("<!--@CANONICAL@-->", url)
                .replace("<!--@DATE_ISO@-->", iso(d))
                .replace("<!--@META@-->", "".join(meta_bits))
                .replace("<!--@BODY@-->", body)
                .replace("<!--@JSONLD@-->", jsonld))

        out = BLOG / slug / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(page, encoding="utf-8")
        built.append({**p, "url": url, "minutes": reading_minutes(md)})

    built.sort(key=lambda x: (str(x.get("date")), x["slug"]), reverse=True)

    # ---- 列表项：标题是唯一的整行链接（h2 a 用 ::after 铺满整行），
    # 标签另给链接，所以不能把整个条目包成 <a>，否则就是嵌套 a，HTML 不合法。
    def post_item(p):
        tags = "".join(
            f'<a href="{tag_href(tag_slug(t))}">{esc(t)}</a>' for t in (p.get("tags") or [])
        )
        return (
            f'      <div class="post">\n'
            f'        <div class="post-top">\n'
            f'          <h2><a href="/blog/{esc(p["slug"])}/">{esc(p["title"])}</a></h2>\n'
            f'          <time datetime="{iso(p.get("date"))}">{iso(p.get("date"))}</time>\n'
            f'        </div>\n'
            f'        <p>{esc(p.get("summary", ""))}</p>\n'
            + (f'        <div class="post-tags">{tags}</div>\n' if tags else "")
            + "      </div>"
        )

    if built:
        posts_html = '    <div class="posts">\n' + "\n".join(post_item(p) for p in built) + "\n    </div>\n"
    else:
        posts_html = '    <div class="posts"><p class="empty">还没有文章。</p></div>\n'

    (BLOG / "index.html").write_text(
        tpl_index.replace("<!--@CSS@-->", css).replace("<!--@POSTS@-->", posts_html),
        encoding="utf-8")

    # ---- 标签页 ----
    # 每个标签一页，列出该标签下的全部文章。文章数不到 3 的标签页设 noindex：
    # 只有一两篇的列表页对搜索引擎没有价值，留着是薄内容。
    tpl_tag = TPL_TAG.read_text(encoding="utf-8")
    tag_map = {}
    for p in built:
        for t in p.get("tags") or []:
            s = tag_slug(t)
            tag_map.setdefault(s, {"label": t, "posts": []})["posts"].append(p)

    for s, info in tag_map.items():
        n = len(info["posts"])
        desc = f"「{info['label']}」标签下的 {n} 篇笔记。" 
        page = (tpl_tag
                .replace("<!--@CSS@-->", css)
                .replace("<!--@TITLE@-->", esc(f'{info["label"]} · 笔记 · 凌零集'))
                .replace("<!--@H1@-->", esc(info["label"]))
                .replace("<!--@DESC@-->", esc(desc))
                .replace("<!--@CANONICAL@-->", f"{SITE}{tag_href(s)}")
                .replace("<!--@ROBOTS@-->", "index,follow" if n >= 3 else "noindex,follow")
                .replace("<!--@POSTS@-->",
                         '    <div class="posts">\n'
                         + "\n".join(post_item(p) for p in info["posts"])
                         + "\n    </div>\n"))
        d = BLOG / "tags" / s
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(page, encoding="utf-8")

    # 标签总览
    if tag_map:
        chips = "\n".join(
            f'      <a href="{tag_href(s)}">{esc(i["label"])}<span>{len(i["posts"])}</span></a>'
            for s, i in sorted(tag_map.items(), key=lambda kv: (-len(kv[1]["posts"]), kv[0]))
        )
        tags_html = f'    <div class="taglist">\n{chips}\n    </div>\n'
        tags_total = len(tag_map)
    else:
        tags_html = '    <div class="posts"><p class="empty">还没有标签。</p></div>\n'
        tags_total = 0

    (BLOG / "tags").mkdir(parents=True, exist_ok=True)
    (BLOG / "tags" / "index.html").write_text(
        tpl_tag
        .replace("<!--@CSS@-->", css)
        .replace("<!--@TITLE@-->", "全部标签 · 笔记 · 凌零集")
        .replace("<!--@H1@-->", "全部标签")
        .replace("<!--@DESC@-->", esc(f"笔记里的 {tags_total} 个标签，点开看该标签下的全部文章。"))
        .replace("<!--@CANONICAL@-->", f"{SITE}/blog/tags/")
        .replace("<!--@ROBOTS@-->", "index,follow")
        .replace("<!--@POSTS@-->", tags_html),
        encoding="utf-8")

    # ---- sitemap ----
    urls = [f'  <url><loc>{SITE}/blog/</loc><lastmod>{iso(built[0]["date"]) if built else ""}</lastmod></url>']
    for p in built:
        urls.append(f'  <url><loc>{p["url"]}</loc><lastmod>{iso(p.get("checked") or p.get("date"))}</lastmod></url>')
    if tag_map:
        urls.append(f'  <url><loc>{SITE}/blog/tags/</loc></url>')
        for s, info in tag_map.items():
            if len(info["posts"]) >= 3:
                urls.append(f'  <url><loc>{SITE}{tag_href(s)}</loc></url>')
    (BLOG / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(urls) + "\n</urlset>\n", encoding="utf-8")

    # ---- 清理已下线内容的旧目录（产物由脚本生成，清掉免得同步古董页）----
    def purge(d, reason):
        for f in sorted(d.rglob("*"), reverse=True):
            f.unlink() if f.is_file() else f.rmdir()
        d.rmdir()
        print(f"  🧹 清理{reason}：{d.relative_to(BLOG)}/")

    keep = {p["slug"] for p in built}
    for d in [x for x in BLOG.iterdir()
              if x.is_dir() and x.name not in keep and x.name not in {"posts", "tags"}]:
        purge(d, "已下线文章")
    for d in [x for x in (BLOG / "tags").iterdir() if x.is_dir() and x.name not in tag_map]:
        purge(d, "已无用标签")

    print(f"✅ /blog/：{len(built)} 篇文章、{len(tag_map)} 个标签" + (f"（{built[0]['slug']} 置顶）" if built else ""))



if __name__ == "__main__":
    main()
