# AGENTS.md — 拾零集（ai-limzero-hub）

凌零集（`ai.limzero.com`）的站点仓库。2026-12-03 起改成**单 Hugo 站、根域直接托管**：根域是门户首页与笔记，`/free/` 是免费 AI 资源子站「拾零集」。给 AI 协作者（和隔一段时间回来的自己）的执行说明。

命名口径（2026-11-30 定）：`ai.limzero.com` = **凌零集 · Limzero AI Hub**（母品牌）；`/free/` = **拾零集 · Limzero Free Hub**；`/dsh/` = **DSH 插件图谱**（另一个仓库）。三个名字不要混用。

## 站点结构

| 路径 | 内容 | 源 |
| --- | --- | --- |
| `/` | 门户首页：两个子站的分类构成 + 精选条目 | `layouts/index.html`，数据 `data/portal.yaml` |
| `/free/` | 拾零集（免费资源导航） | `content/free/` + `layouts/free-home.html` |
| `/blog/` | 笔记：列表、文章、标签 | `content/blog/` + `layouts/blog/` |
| `/dsh/` | DSH 插件图谱 | `dsh-plugin-hub` 仓库单独部署，本仓库不碰 |

🔴 **根域是 Hugo 的 baseURL**（`config.toml`、`deploy.sh`、CI 三处必须一致）。`/free/` 是内容 section，不是独立站；不要再用「子路径站」的旧配置。

## 首页（/）

- 页面在 `layouts/index.html`，是独立完整 HTML（不走 `baseof`），设计/文案直接改这里。
- 数字、分类胶囊、精选条目不能手写：源在 `data/resources.yaml`、`../dsh-plugin-hub/content/plugins/`，
  选哪几条在 `data/featured.yaml`。
- 构建前跑 `python3 scripts/gen_portal_data.py` 生成 `data/portal.yaml`；部署脚本会自动执行。
  生成失败会沿用仓库里现有的 `data/portal.yaml`。

## 免费资源（/free/）

- `data/resources.yaml` 是唯一内容源；`python3 scripts/gen_resources.py` 生成
  `content/free/resources/<slug>.md` 与 `content/free/categories/<type>/_index.md`（不入库）。
- 资源详情页 front matter 由脚本写入 `type: resources`，命中 `layouts/resources/single.html`。
- 分类页是 `content/free/categories/<slug>/_index.md`，`layout: category`，模板直接读 `hugo.Data.resources`。
  分类**不再走 Hugo taxonomy**，`/free/categories/` 是实体 section 页面。
- `/free/` 首页是 `content/free/_index.md`（`layout: free-home`）+ `layouts/free-home.html`。

## 笔记（/blog/）

- 一篇文章就是一个 `content/blog/<slug>.md`，`<slug>` 就是 URL 段（`/blog/<slug>/`，定下别改）。
  front matter 写 `title` / `date` / `lastmod` / `summary` / `tags`，正文直接写 Markdown。
- 列表页 `layouts/blog/list.html`，文章页 `layouts/blog/single.html`，共用 `layouts/blog/baseof.html`。
- 标签走 Hugo taxonomy，`config.toml` 的 `[permalinks] tags = "/blog/tags/:slug/"` 把 term 页固定在
  `/blog/tags/<tag>/`；总览页是 `content/blog/tags/_index.md`（`layout: blog-tags`）。
- **不足 3 篇的标签页 `noindex,follow` 且不进 sitemap**（`layouts/partials/blog/doc-start.html` 与
  `layouts/sitemap.xml` 两处都判了，改规则要同时改）。满 3 篇自动转正。
- `/tags/` 是 Hugo 自动生成的 taxonomy 总览，nginx 301 到 `/blog/tags/`；不要把它当入口。
- 不写出处框：改写稿按本站文章对待，不要再加 `source_*` 字段或第三方署名。

## 路径铁律

- 模板里站内链接用 `relURL`，**参数不能带前导斜杠**：
  `{{ "free/categories/" | relURL }}` → `/free/categories/`；
  `{{ "" | relURL }}` → `/`；不要写 `{{ "/free/" | relURL }}`。
- `/free/` 下的页面必须显式带 `free/` 前缀；根门户/笔记用根路径。
- `/dsh/` 是另一个子站，必须写死绝对路径 `/dsh/`，不能吃本站前缀。
- 新增页面/组件后扫一遍：
  `grep -rhoE '(href|src)=/[A-Za-z][^ >"]*' public/`，只允许 `/free/`、`/blog/`、`/dsh/`
  与根静态资源（`/css/`、`/js/`、`/icons/`、`/favicon.svg` 等）。

## 环境

- `hugo v0.166.0+extended`（与 CI `.github/workflows/build.yml` 锁同版，别升）
- `python3` + `PyYAML`

## 命令

```bash
python3 scripts/gen_resources.py     # data/resources.yaml → content/free/resources + categories
python3 scripts/gen_portal_data.py   # 资源 + DSH 插件 → data/portal.yaml
python3 scripts/validate.py          # 构建前闸门
hugo --minify                        # 本地构建（baseURL 已是根域）
bash deploy/deploy.sh                # 部署（唯一上线路径）
```

## 文件边界

| 文件 / 目录 | 规则 |
| --- | --- |
| `data/resources.yaml` | **唯一资源内容源**，手写 |
| `data/featured.yaml` | 首页精选清单，只存 slug / id |
| `data/portal.yaml` | `gen_portal_data.py` 产物，构建用 |
| `content/free/resources/*.md`、`content/free/categories/*.md` | 生成物，**不入库** |
| `content/free/{resources,categories}/_index.md` | 手写 section 首页，**必须入库** |
| `content/blog/*.md` | 手写笔记，入库 |
| `public/` | 构建产物，不入库 |

## 铁律（违反 = 事故）

1. **部署只走 `deploy/deploy.sh`，不经 GitHub；先上线再 push**（push 到 main 才触发 CI，Actions 延迟 2~3h）。
2. **`--delete` 必须保护 `dsh/`**：站点根同时挂着另一个仓库的子站；GNU rsync 用 `P dsh/` 过滤，绝不能用 macOS 自带 openrsync。
3. **不做核验状态机制**（`verify_status` 已删，勿再提）；资源失效直接删条目。
4. **只收官方原生免费资源**，批量扩充必须人工 filter。
5. **来源标注**：remark 不引公众号/自媒体作「核实」出处；统一 `official_url` / `rule_url` + `source_id`；额度一律标「以官网为准」。
6. **元信息唯一出口 = `layouts/partials/seo.html` + `partials/schema.html`**，别在 baseof 硬写 description。
7. **sitemap lastmod 由 `gen_resources.py` 写进 front matter**；禁 `now()`，别开 `enableGitInfo`（content 在 .gitignore，反而把 `.Date` 清零）。
8. **`content/free/{resources,categories}/_index.md` 必须入库**（.gitignore 只放行这两个 `_index.md`）；prune 的 keep 集合要含它们。
9. **首页不加载 AdSense**（`homePageAds=false`）；`/free/` 首页被 `free_home` 标记为列表首页，也不加载；详情 / 分类页照常。
10. **stats 数字构建期静态渲染**（移动端 CLS 主因）；别改成客户端 JS 渲染。

## 扩充流程

`data/sources.yaml` → `scripts/discover.py`（产出 `inbox/candidates.json`）→ 人工写 `inbox/<批次>.yaml` → `scripts/ingest.py` 合入 `data/resources.yaml`。

## 图标

`static/icons/<slug>.png`（域名根 `/icons/`），缺图回退首字母色块。
