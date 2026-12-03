#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DSH 插件图谱 · 内容生成

data/dsh/sources.yaml + data/dsh/plugins.yaml + data/dsh/categories.yaml
        ↓ 校验 / 去重 / 计算仓库确认数
content/dsh/plugins/*.md、data/dsh/derived.json

用法：python3 tools/dsh/build_data.py
只依赖 Python 标准库 + PyYAML。content/dsh/plugins/ 由本脚本全权管理，请勿手改。

2026-12-03 并入主站 ai-limzero-hub 后：不再生成 static/search.json（全站统一一份
/search-index.json，见 layouts/index.searchindex.json）；插件标签走 plugin_tags。

内容来源：每个插件以官方 GitHub 仓库（repo）为准，简介/安装/功能亮点均依据 README 整理；
公众号与社区文章仅作为「发现来源 / 参考」（refs），不渲染原文、不作为正文。
只收能核实到官方仓库的插件：缺 repo 直接报错，不留「待确认」占位条目。
"""
import html
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.exit("缺少 PyYAML：pip3 install pyyaml")

# 2026-12-03 并入主站 ai-limzero-hub：本文件现在位于 tools/dsh/，
# 比原来深一层，所以取仓库根要往上三级（dsh → tools → 仓库根）。
ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "dsh"
CONTENT = ROOT / "content" / "dsh"
STATIC = ROOT / "static"

KIND_LABEL = {
    "wechat": "公众号",
    "official": "官方文档",
    "encyclopedia": "百科",
    "media": "第三方媒体",
    "catalog": "目录站",
    "guide": "教程 / 指南",
}
STATUS_LABEL = {
    "official": "官方",
    "community": "社区",
    "unknown": "原文未说明",
}
STANCE_LABEL = {
    "印证": "印证",
    "补充": "补充",
    "仅提及": "仅提及",
    "有出入": "有出入",
}
VALID_STANCE = set(STANCE_LABEL)
REQUIRED_PLUGIN = ("id", "name", "category", "status", "summary")


def load(name):
    path = DATA / name
    if not path.exists():
        sys.exit(f"缺少数据文件：{path}")
    with path.open(encoding="utf-8") as f:
        return yaml.safe_load(f) or []


def dump_yaml(obj):
    return yaml.safe_dump(
        obj, allow_unicode=True, sort_keys=False, default_flow_style=False, width=10000
    )


def write_if_changed(path, text):
    """内容没变就不写。

    2026-11-27：以前每次构建都无条件重写全部产物，于是「内容一模一样、只是 mtime 变了」
    的文件也会被 git 看到、被 rsync 重传、被 Hugo 重渲染。写入前比对一次，
    没变就一个字节都不落盘，后面的链路自然全部跳过。
    """
    try:
        if path.exists() and path.read_text(encoding="utf-8") == text:
            return False
    except OSError:
        pass
    path.write_text(text, encoding="utf-8")
    return True


def write_front_matter(path, front, body):
    write_if_changed(path, "---\n" + dump_yaml(front) + "---\n\n" + body.strip() + "\n")


INSTALL_KINDS = ("plain", "named", "git", "release", "local", "manual", "none")


def install_kind(install):
    """把安装命令归成 7 类，给卡片徽章与「只看一键装」筛选。

    只按命令文本判断，不推测可行性：
      plain   —— 裸包名，一条 add 就能装
      named   —— 包名带作用域或版本，漏一个字符就装不上
      git     —— 从 Git 仓库装
      release —— 用 GitHub Release 的 tgz
      local   —— 本地目录构建后安装
      manual  —— 有前置步骤 / 管道 / 多步操作
      none    —— README 没给命令
    """
    s = (install or "").strip()
    if not s:
        return "none"
    if any(x in s for x in ("先", "&&", "|", "；", ";")):
        return "manual"
    if "github:" in s:
        return "git"
    if ".tgz" in s or ".tar.gz" in s or "releases/download" in s or "/archive/" in s:
        return "release"
    if s.endswith(" add .") or " add ./" in s:
        return "local"
    m = re.search(r"\badd\s+(\S+)\s*$", s)
    if m:
        pkg = m.group(1)
        # 直接给仓库地址（含 git+ 协议）的，本质是从仓库取代码，不是 npm 包，
        # 不能算「一键装」——离线或 GitHub 不通就直接失败。
        if pkg.startswith(("http://", "https://", "git+", "git@", "ssh://")):
            return "git"
        if "@" in pkg:
            return "named"
        return "plain"
    return "manual"


HOST_TOK = re.compile(r"^(>=|>|<=|<|=)?\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?$")


def host_range(value):
    """把 dsh_host 规范成「>=X <Y」形式；非法返回 None 交给调用方报错。

    只接受空格分隔的比较项，以及裸版本号（按「最低版本」处理）。
    刻意不实现 ^ / ~ / || 与「0.2.x」这类写法：
      - README 里的写法就是 >= / < 或一句话，多一套语法只会让我猜错；
      - 猜错的代价是把一个其实能装的插件从结果里藏掉，比不做筛选更糟。
    转换成一句话就说不清的（版本→插件版本的对应表、Web/Desktop 两条线），
    不写 dsh_host，只写 dsh_host_note，由前端当「未声明」处理、永不隐藏。
    """
    s = " ".join((value or "").split())
    if not s:
        return None
    out = []
    for tok in s.split(" "):
        if not HOST_TOK.match(tok):
            return None
        out.append(tok if tok[0] in "><=" else ">=" + tok)
    return " ".join(out)


def host_label(rng):
    """卡片徽章的短标签：只有下限就「≥0.2.2」，有上限就「0.1.0–0.2.0」。

    完整区间仍留在 dsh_host（详情页展示、卡片 title 属性也用），
    这里只生成「一眼看懂」的短版：有上限时不再只显示下限，
    避免把「>=0.1.0 <0.2.0」误读成「0.1.0 以上都能用」。
    """
    toks = rng.split(" ")

    def strip_ver(tok):
        for pre in (">=", "<="):
            if tok.startswith(pre):
                return tok[len(pre):]
        if tok[:1] in (">", "<"):
            return tok[1:]
        return tok

    lo = strip_ver(toks[0])
    if len(toks) > 1 and toks[1].startswith("<"):
        return f"{lo}–{strip_ver(toks[1])}"
    return "≥" + lo


def main():
    sources = load("sources.yaml")
    categories = load("categories.yaml")
    plugins = load("plugins.yaml")

    errors = []
    source_ids = [s.get("id") for s in sources]
    source_map = {s["id"]: s for s in sources if s.get("id")}
    if len(source_ids) != len(set(source_ids)):
        errors.append("sources.yaml 里有重复的 id")
    for s in sources:
        for key in ("id", "title", "kind", "publisher", "url"):
            if not s.get(key):
                errors.append(f"来源 {s.get('id')} 缺字段 {key}")
        if s.get("kind") not in KIND_LABEL:
            errors.append(f"来源 {s.get('id')} 的 kind 不合法：{s.get('kind')}")

    cat_ids = [c["id"] for c in categories]
    cat_map = {c["id"]: c["label"] for c in categories}
    if len(cat_ids) != len(set(cat_ids)):
        errors.append("categories.yaml 里有重复的 id")
    if "builtin" in cat_ids:
        errors.append("categories.yaml 不应含 builtin：官方内置能力开箱即用，本站不展示")

    plugin_ids = [p.get("id") for p in plugins]
    if len(plugin_ids) != len(set(plugin_ids)):
        errors.append("plugins.yaml 里有重复的 id")
    warnings = []
    for p in plugins:
        for key in REQUIRED_PLUGIN:
            if not p.get(key):
                errors.append(f"插件 {p.get('id')} 缺字段 {key}")
        if p.get("status") == "builtin" or p.get("category") == "builtin":
            errors.append(
                f"插件 {p.get('id')} 是官方内置能力：本站只收需要额外安装的插件，请勿建条目"
            )
        if p.get("category") not in cat_ids:
            errors.append(f"插件 {p.get('id')} 的分类不存在：{p.get('category')}")
        if p.get("status") not in STATUS_LABEL:
            errors.append(f"插件 {p.get('id')} 的 status 不合法：{p.get('status')}")
        # refs（参考来源）：优先用 refs 列表，否则从旧 mentions 的 source 字段推导；
        # 公众号等文章只作为发现来源，不要求原文引文。
        refs = p.get("refs") or [m.get("source") for m in p.get("mentions") or []]
        for r in refs:
            if r not in source_map:
                errors.append(f"插件 {p.get('id')} 引用了不存在的来源：{r}")
        if not p.get("repo"):
            errors.append(
                f"插件 {p.get('id')} 缺少 repo：本站只收已确认官方仓库的插件，"
                "找不到可信仓库就不要建条目（不要留空占位）"
            )

    # 别名撞车检查：只警告，不阻断（撞车往往正是需要人工合并的信号）
    names = {}
    for p in plugins:
        for key in [p["name"]] + (p.get("aliases") or []):
            k = key.strip().lower()
            if k in names and names[k] != p["id"]:
                warnings.append(f"别名「{key}」同时出现在 {names[k]} 与 {p['id']}")
            names[k] = p["id"]

    # ── 易混台账校验（data/confusions.yaml）──────────────────────
    # 内容由人工按各条 notes 整理，脚本只校验引用的插件 id 都真实存在，
    # 避免易混页链到不存在的条目。文件不存在就跳过（不是必需文件）。
    confusions = {}
    conf_path = DATA / "confusions.yaml"
    if conf_path.exists():
        with conf_path.open(encoding="utf-8") as f:
            confusions = yaml.safe_load(f) or {}
    pid_set = set(plugin_ids)
    for g in confusions.get("same_name") or []:
        if not g.get("key"):
            errors.append("confusions.yaml: same_name 有一组缺 key")
        for it in g.get("items") or []:
            if it.get("id") not in pid_set:
                errors.append(
                    f"confusions.yaml: 「{g.get('key')}」引用了不存在的插件 id：{it.get('id')}"
                )
    for g in confusions.get("package_name") or []:
        if g.get("id") not in pid_set:
            errors.append(
                f"confusions.yaml: package_name 引用了不存在的插件 id：{g.get('id')}"
            )

    if errors:
        print("数据校验未通过：", file=sys.stderr)
        for e in errors:
            print("  ✗ " + e, file=sys.stderr)
        sys.exit(1)

    # ── 派生字段 ────────────────────────────────────────────────
    # GitHub 仓库数据（star / fork / 最后更新）：由 tools/fetch_repo_stats.py 抓取，
    # 缓存进 data/repo_stats.json。没抓到就是 None，页面上按「暂无」处理，不编造。
    repo_stats, repo_stats_at = {}, ""
    stats_path = DATA / "repo_stats.json"
    if stats_path.exists():
        try:
            _rs = json.loads(stats_path.read_text(encoding="utf-8"))
            repo_stats = _rs.get("repos", {}) or {}
            repo_stats_at = _rs.get("generated_at", "")
        except Exception as exc:
            print(f"⚠ data/repo_stats.json 解析失败，跳过 GitHub 数据：{exc}", file=sys.stderr)

    # 条目最后更新时间：由 tools/entry_updated.py 从 git 历史推导（改了这条才记这天），
    # 构建只读产物，不跑 git。用来替代原来的「本站整理于 <构建时间>」——那个每次部署都变。
    entry_updated, entry_updated_at = {}, ""
    eu_path = DATA / "entry_updated.json"
    if eu_path.exists():
        try:
            _eu = json.loads(eu_path.read_text(encoding="utf-8"))
            entry_updated = _eu.get("entries", {}) or {}
            entry_updated_at = _eu.get("generated", "")
        except Exception as exc:
            print(f"⚠ data/entry_updated.json 解析失败，跳过条目更新时间：{exc}", file=sys.stderr)

    GH_KEYS = ("stars", "forks", "issues", "language", "license", "pushed_at", "archived")

    def human(n):
        """星标 / Fork 缩写：上万才用 k（12.9k），一万以下给原数，比「1k」诚实。"""
        if n is None:
            return None
        if n >= 10000:
            return f"{n / 1000:.1f}k"
        return str(n)

    def _median(nums):
        vals = sorted(nums)
        if not vals:
            return None
        mid = len(vals) // 2
        return vals[mid] if len(vals) % 2 else round((vals[mid - 1] + vals[mid]) / 2)

    def pushed_days(pushed_at):
        """仓库最近提交距今多少天，只用来判断「久未更新」。

        2026-11-27：这里原来直接把「N 天前有提交」写进产物，而参照物是当前时钟——
        只要某个仓库的 pushed_at 时刻一过，它的标签就从「昨天」翻成「2 天前」，
        于是每天都有上百个 md 无意义地变脏（git 脏、rsync 重传、Hugo 重渲染）。
        现在产物里只留绝对日期 pushed_date + stale 布尔，相对天数交给前端按需现算。
        """
        if not pushed_at:
            return None
        try:
            ts = datetime.strptime(pushed_at[:19], "%Y-%m-%dT%H:%M:%S")
        except ValueError:
            return None
        today = datetime.now(timezone.utc).replace(tzinfo=None).date()
        return max((today - ts.date()).days, 0)

    total_refs = 0
    for p in plugins:
        # 参考来源（发现来源）：优先 refs，否则从旧 mentions 的 source 推导
        raw_refs = p.get("refs") or [m.get("source") for m in p.get("mentions") or []]
        seen, refs = set(), []
        for r in raw_refs:
            if r and r not in seen:
                seen.add(r)
                refs.append(
                    {
                        "id": r,
                        "title": source_map[r]["title"],
                        "url": source_map[r]["url"],
                        "kind_label": KIND_LABEL[source_map[r]["kind"]],
                        "publisher": source_map[r]["publisher"],
                    }
                )
        p["refs"] = refs
        total_refs += len(refs)

        # refs 去重后如果比原文短，说明 yaml 里有重复行（不影响产物，但台账会虚高）
        if len(raw_refs) != len(seen):
            warnings.append(
                f"插件 {p.get('id')} 的 refs 有 {len(raw_refs) - len(seen)} 条重复，已自动去重"
            )

        p["source_count"] = len(seen)
        p["repo_confirmed"] = bool(p.get("repo"))
        # 安装形态：卡片徽章 + 首页「只看一键装」筛选都读这个字段
        p["install_kind"] = install_kind(p.get("install"))
        # 宿主版本约束：能写成区间的进 dsh_host（前端可算），
        # 写不成的（版本→插件版本对照、Web/Desktop 双线）只留 dsh_host_note。
        if p.get("dsh_host"):
            rng = host_range(p["dsh_host"])
            if not rng:
                errors.append(
                    f"插件 {p.get('id')} 的 dsh_host 写法不合法：{p['dsh_host']!r}"
                    "（只支持 >= / > / <= / < 加空格分隔，或裸版本号）"
                )
            p["dsh_host"] = rng or p["dsh_host"]
            p["dsh_host_label"] = host_label(p["dsh_host"])

        # GitHub 公开数据：只留展示需要的字段，别把整包元数据塞进 HTML
        slug = ""
        repo = p.get("repo") or ""
        if repo.startswith("https://github.com/"):
            slug = "/".join(repo[len("https://github.com/"):].strip("/").split("/")[:2])
        raw = repo_stats.get(slug) or {}
        gh = {k: raw.get(k) for k in GH_KEYS if raw.get(k) is not None}
        if gh:
            gh["slug"] = slug
            gh["stars_label"] = human(gh.get("stars"))
            gh["forks_label"] = human(gh.get("forks"))
            if gh.get("pushed_at"):
                gh["pushed_date"] = gh["pushed_at"][:10]
                days = pushed_days(gh["pushed_at"])
                if days is not None:
                    # 只留一个几乎不翻的布尔；相对天数由前端按 data-pushed 现算
                    gh["stale"] = days > 180
        p["gh"] = gh or None
        # 条目本身最近一次被改动是哪天（不含 refs 这类内部台账）
        p["entry_updated"] = entry_updated.get(p["id"])
        p["category_label"] = cat_map[p["category"]]
        p["status_label"] = STATUS_LABEL[p["status"]]
        # 已确认官方仓库的排前面，其次参考文章多的排前面
        p["weight"] = (1000 if p["repo_confirmed"] else 0) + p["source_count"] * 10
        p["url"] = f"/dsh/plugins/{p['id']}/"

    # ── 生成插件页 ──────────────────────────────────────────────
    # 来源台账（data/sources.yaml）只作仓库内部记录：校验 refs 完整性用，
    # 2026-11-18 起站点不再生成来源页、也不在页面上展示任何来源信息。
    sdir = CONTENT / "sources"
    if sdir.exists():
        for old in sdir.glob("*.md"):
            old.unlink()
        try:
            sdir.rmdir()
        except OSError:
            pass

    pdir = CONTENT / "plugins"
    pdir.mkdir(parents=True, exist_ok=True)
    # 2026-11-27 修：以前这里把 147 个 md 全部 unlink() 再重建，于是 write_if_changed()
    # 里的 path.exists() 恒为 False —— 比对形同虚设，每个 md 的 inode/mtime 每次都换。
    # 现在只删「已经没有对应条目」的孤儿 md，其余交给 write_if_changed：
    # 内容没变就不落盘，mtime 保持不变，rsync 不用 --checksum 也能跳过。
    keep_md = {"_index.md"} | {f"{p['id']}.md" for p in plugins}
    for old in pdir.glob("*.md"):
        if old.name not in keep_md:
            old.unlink()

    write_front_matter(
        pdir / "_index.md",
        # 并入主站后这里不再是「站点首页」，而是 content/dsh/ 下的嵌套 section。
        # type 默认会继承第一级目录（dsh），那样会命中 layouts/dsh/list.html（板块首页），
        # 所以显式用 layout 指到插件库列表模板。
        {
            "title": "插件库",
            "description": "按官方仓库整理的 DSH 插件条目",
            "layout": "plugins-list",
        },
        "全部插件条目。每条都链到官方 GitHub 仓库，简介、安装与功能亮点以 README 为准。",
    )
    for p in plugins:
        # refs / source_count 只用于内部台账与排序，不进产物（站点不展示任何来源信息）
        payload = {k: v for k, v in p.items() if k not in ("refs", "source_count")}
        front = {
            "title": p["name"],
            "description": p["summary"],
            # 并入主站后 dsh 是第一级目录，Section 一律是 "dsh"；
            # 靠 type 把插件详情页从 about/guide 那批里摘出来，模板才能各走各的。
            "type": "plugins",
            "categories": [p["category"]],
            # 主站的 tag（札记标签）已经占用了 tags 这个 taxonomy，且 permalink 绑在
            # /blog/tags/ 上。同一个 taxonomy 只能有一套 URL 规则，所以插件的标签
            # 改用 plugin_tags，在 config.toml 里映射到 /dsh/tags/。
            "plugin_tags": p.get("tags") or [],
            "weight": p["weight"],
            "params": {"plugin": payload, "generated": True},
        }
        # sitemap 的 lastmod 用「这一条内容最后被改动的日期」，而不是构建时间或提交时间：
        # 每次部署都会重写全部 md，若交给 git 时间，整站 190 多个 URL 的 lastmod 会一起跳到今天，
        # 爬虫那边就等于每次都说「全站刚更新」，信号彻底失真。
        if p.get("entry_updated"):
            front["lastmod"] = p["entry_updated"]
        # 正文就是 summary 原文。goldmark 的 renderer.unsafe=true 会原样执行 raw HTML，
        # 若某条 summary 混进 <script> 会直接执行（近乎自 XSS）。这里转义一次：
        # 纯文本摘要显示不变，标签会变成字面文本而不是被浏览器解析。
        write_front_matter(pdir / f"{p['id']}.md", front, html.escape(p["summary"]))

    # ── 搜索索引 ────────────────────────────────────────────────
    # 2026-12-03 并入主站后不再生成 static/search.json：
    # 全站只有一份 /search-index.json，由 layouts/index.searchindex.json 在构建期
    # 遍历插件页现算（字段直接取 params.plugin）。两份索引并存的年代结束了，
    # /dsh/search.json 由 nginx 301 到 /search-index.json 兜旧缓存。

    # ── 派生统计 ────────────────────────────────────────────────
    # 🔴 2026-11-18 用户决定：站点不再有「来源」板块。
    # derived.json 会随站点发布，所以这里绝不能带任何来源标题 / 链接 / 计数。
    derived = {
        "generated_at": None,
        "generated_date": None,
        "stats": {
            "plugins": len(plugins),
            "repos_confirmed": sum(1 for p in plugins if p["repo_confirmed"]),
            "categories": len(categories),
            # 星标只做「中位数」不做合计：合计会被 DSH 本体仓库（28 万星）和几个大项目拉偏，
            # 中位数才代表「典型插件大概多少星」，也不会误导成插件生态总量。
            "stars_median": _median(
                [p["gh"]["stars"] for p in plugins if p["gh"] and p["gh"].get("stars") is not None]
            ),
            "stars_median_label": human(
                _median(
                    [p["gh"]["stars"] for p in plugins if p["gh"] and p["gh"].get("stars") is not None]
                )
            ),
            "gh_synced": sum(1 for p in plugins if p["gh"]),
            "gh_synced_at": repo_stats_at,
            # 安装形态分布：首页「只看一键装」用它显示真实条数，不写死
            "install_kinds": {
                k: sum(1 for p in plugins if p["install_kind"] == k) for k in INSTALL_KINDS
            },
            "plain_count": sum(1 for p in plugins if p["install_kind"] == "plain"),
            # 宿主版本：能参与筛选的是 host_ranges（有区间），
            # host_notes 是「README 要求了版本但写成对照表」，前端一并当未声明、不隐藏。
            "host_ranges": sum(1 for p in plugins if p.get("dsh_host")),
            "host_notes": sum(
                1 for p in plugins if not p.get("dsh_host") and p.get("dsh_host_note")
            ),
            "confusions": {
                "same_name": len(confusions.get("same_name") or []),
                "package_name": len(confusions.get("package_name") or []),
            },
        },
        "categories": [
            {
                "id": c["id"],
                "label": c["label"],
                "desc": c["desc"],
                "count": sum(1 for p in plugins if p["category"] == c["id"]),
            }
            for c in categories
        ],
        "category_map": cat_map,
        "status_label": STATUS_LABEL,
    }
    # 时间戳只在「别的内容真的变了」时才更新，否则每次构建 derived.json 都会变脏，
    # 而它又是随站点发布的产物 —— 一个 generated_at 就足以让每次部署都重传。
    derived_path = DATA / "derived.json"
    prev = {}
    try:
        prev = json.loads(derived_path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        prev = {}
    body = {k: v for k, v in derived.items() if k not in ("generated_at", "generated_date")}
    prev_body = {k: v for k, v in prev.items() if k not in ("generated_at", "generated_date")}
    if body == prev_body and prev.get("generated_at"):
        derived["generated_at"] = prev["generated_at"]
        derived["generated_date"] = prev.get("generated_date")
    else:
        now = datetime.now()
        derived["generated_at"] = now.strftime("%Y-%m-%d %H:%M")
        derived["generated_date"] = now.strftime("%Y-%m-%d")
    write_if_changed(derived_path, json.dumps(derived, ensure_ascii=False, indent=2))

    print(f"✓ 校验通过：{len(plugins)} 个插件 / {len(categories)} 个分类")
    print(f"  已确认官方仓库 {derived['stats']['repos_confirmed']}")
    print(f"  台账（不上站）：{len(sources)} 条来源 / {total_refs} 条参考，仅用于 refs 完整性校验")
    if warnings:
        print(f"  ⚠ 提示 {len(warnings)} 条：")
        for w in warnings[:10]:
            print("    - " + w)


if __name__ == "__main__":
    main()
