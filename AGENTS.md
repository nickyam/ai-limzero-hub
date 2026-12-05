# AGENTS.md — 凌零集（ai-limzero-hub）

凌零集（`ai.limzero.com`）的站点仓库。2026-12-03 起是**单 Hugo 站、根域直接托管**，三个板块共用一套页头页脚、一套样式、一个站内搜索。给 AI 协作者（和隔一段时间回来的自己）的执行说明。

命名口径（2026-12-03 定，覆盖 11-30 版）：

| 位置 | 名字 | 英文 |
| --- | --- | --- |
| 母品牌 | **凌零集** | **Limzero AI Hub** |
| `/free/` | **AI 资源清单** | AI Resource List |
| `/dsh/` | **DSH 插件图谱** | DSH Plugin Atlas |
| `/blog/` | **札记** | Notes |

旧名「拾零集」「笔记」「AI Hub」全部作废，不要再出现在页面、模板、文档或提交信息里。三个板块各回答一个问题：清单答「有什么」、图谱答「装哪个」、札记答「值不值得」。

## 站点结构

| 路径 | 内容 | 源 |
| --- | --- | --- |
| `/` | 门户首页：三个板块入口 + 混排时间线 + 分类构成 | `layouts/index.html`，数据 `data/portal.yaml` |
| `/free/` | AI 资源清单总览（分类卡片 + 最近收录，分类数由数据现算） | `content/free/_index.md` + `layouts/free-home.html` |
| `/free/resources/` | 全部条目检索台（6 维筛选，条数由 `hugo.Data.resources` 现算） | `content/free/resources/_index.md`（`full_list: true`）+ `layouts/_default/section.html` |
| `/free/categories/` | 分类总览 | `content/free/categories/_index.md` + `layouts/categories.html` |
| `/free/about/` | 收录说明（口径与纠错） | `content/free/about.md` |
| `/about/` | 全站「关于本站」 | `content/about.md` |
| `/blog/` | 札记列表 / 文章 / 标签 | `content/blog/` + `layouts/blog/` |
| `/search-index.json` | ⌘K 站内搜索索引（构建期生成） | `layouts/index.searchindex.json` |
| `/dsh/` | DSH 插件图谱：首页、插件库（分页）、插件详情、分类/标签、易混名单 | `content/dsh/` + `layouts/dsh/`、`layouts/plugins/`、`layouts/plugin_tags/`、`layouts/categories/` |

🔴 **根域是 Hugo 的 baseURL**（`config.toml`、`deploy.sh`、CI 三处必须一致）。`/free/`、`/blog/` 都是内容 section，不是独立站；不要再用「子路径站」的旧配置。

`/dsh/` 交互：图谱首页的卡片小徽章（安装形态 / 官方发布 / 久未更新 / 分类）点击即筛，和分类胶囊、搜索、宿主版本叠加；状态写进 `?c=&q=&k=&o=&s=&v=&p=`，条件芯片可单个撤销。其他页面上的同名徽章是跳回 `/dsh/` 并带同一条件的链接。整卡点击委托必须放过 `a` 与 `button`，`hidden` 显隐依赖 main.css 的全局兜底规则。

## 外壳（所有页面共用）

- `layouts/_default/baseof.html` 是唯一外壳，按 `container` / `home` / `narrow`（札记）三档宽度切换，并加载 `site.js`、`cards.js`、`filters.js`。
- `partials/header.html`：品牌（凌 + 凌零集 + Limzero AI Hub）→ 回 `/`；主导航只有三个板块；右侧 ⌘K 搜索 + 明暗切换；≤820px 收进抽屉 `#mnav`。
- 板块内不再有二级导航（`section-bar` 已于 2026-12-03 删除，`/blog/` 的标题区也删了）；
  板块内页面的入口一律靠「板块首页内联按钮 + 页脚」，新增页面必须先在这两处铺入口。
- `partials/footer.html`：四列（品牌 / 逛 / 关于 / 联系）+ 底栏（© 年份、免责、备案号 `site.Params.icp`）。
- 样式以 `assets/css/main.css` 为唯一基础层（13 节，见文件内分节注释）：变量、页头页脚、卡片、检索台、长文、chroma 全在这里。
  插件板块另有一层 `assets/css/dsh.css`，**只放插件特有组件**，所有 `--color-*` 都别名到 main.css 的 `--bg/--fg/--accent/--r/--w`，
  不再有第二套色板、第二套字体、第二个暗色块。页面加载顺序必须是 main.css → dsh.css。
  已删除且不要复活：`blog.css`、`theme.js`、`modal.js`、`dsh-search.js`、`partials/dsh/{header,footer,search-dialog}.html`、`static/fonts/*`（Hanken Grotesk / Plex Mono / Newsreader 全部下线，改走 system 栈）。
- 搜索面板在 `partials/search-panel.html`，索引由 `layouts/index.searchindex.json` 在构建期生成（板块 3 + 全部资源 + 插件 154 + 札记 4 + 页面 7）。

## 首页（/）

- 六个区块：hero（标题 + 统计）→ 三块板块卡 → 混合时间线（资源 / 插件 / 札记按日期取前 7）→ 分类双列 → 页脚。hero 里**不放搜索框**（与右上角 ⌘K 重复）。
- 数字、分类胶囊、条目行不能手写：源在 `data/resources.yaml`、`../dsh-plugin-hub/content/plugins/`，
  精选哪几条在 `data/featured.yaml`。
- 构建前跑 `python3 scripts/gen_portal_data.py` 生成 `data/portal.yaml` 与 `data/dsh_index.yaml`；部署脚本会自动执行。
  生成失败会沿用仓库里现有的 `data/portal.yaml`。

## AI 资源清单（/free/）

- `data/resources.yaml` 是唯一人工内容源；`python3 scripts/gen_resources.py` 生成
  `data/resources_active.yaml`（对外可见子集）、`content/free/resources/<slug>.md` 与
  `content/free/categories/<type>/_index.md`（后两类不入库）。
- 链接 404/410 要连续命中两次且间隔 ≥6 小时（或累计 3 次且跨 ≥3 天）才写 `status: expired` / `expired_on` / `expired_reason`；单次命中只把证据写入 `reports/dead_link_hits.json`（本地留档、不入库）并告警，链接恢复即清零。`expires_on` / `expires_at` 到期的活动只隐藏、不改 `status`。
- 域名变更 / 403 / 超时 / 免费档状态存疑进 `ai_review.py` 队列；AI 读证据后高置信才写回，中低置信留队列下轮复查。
  两者都只留在主库、不进 active 子集；Hugo 模板、门户数据、链接巡检一律读 active 口径。详见 README「下架失效资源」。
- 资源详情页 front matter 由脚本写入 `type: resources`，命中 `layouts/resources/single.html`。
- 分类页是 `content/free/categories/<slug>/_index.md`，`layout: category`，模板直接读 `hugo.Data.resources_active`。
  分类**不走 Hugo taxonomy**，`/free/categories/` 是实体 section 页面；分类文案在 `partials/cat-blurb.html`。
- **检索台的 6 个 `<select>` 的 `<option>` 由 Hugo 构建期渲染**（不再是 JS 注入），无 JS 时也能选；`filters.js` 只负责过滤。
- 卡片整块可点（`data-href` + `cards.js`），不再有弹窗详情；`rel="noopener noreferrer nofollow"`。

## 札记（/blog/）

- 一篇文章就是一个 `content/blog/<slug>.md`，`<slug>` 就是 URL 段（`/blog/<slug>/`，定下别改）。
  front matter 写 `title` / `date` / `lastmod` / `summary` / `tags` / `related_cat`，正文直接写 Markdown。
- `related_cat` 填资源分类名（如 `云服务器·容器`），文章页会自动列出该分类下的条目，清单 ↔ 札记双向可达。
- 列表页 `layouts/blog/list.html`，文章页 `layouts/blog/single.html`，共用 `baseof`（`narrow` 宽度）。
- 标签走 Hugo taxonomy，`config.toml` 的 `[permalinks] tags = "/blog/tags/:slug/"` 把 term 页固定在
  `/blog/tags/<tag>/`；总览页是 `content/blog/tags/_index.md`（`layout: blog-tags`）。
- **不足 3 篇的标签页 `noindex,follow` 且不进 sitemap**（`layouts/blog/list.html` 与
  `layouts/sitemap.xml` 两处都判了，改规则要同时改）。满 3 篇自动转正。
- `/tags/` 是 Hugo 自动生成的 taxonomy 总览，nginx 301 到 `/blog/tags/`；不要把它当入口。
- 不写出处框：改写稿按本站文章对待，不要再加 `source_*` 字段或第三方署名。

## 路径铁律

- 模板里站内链接用 `relURL`，**参数不能带前导斜杠**：
  `{{ "free/categories/" | relURL }}` → `/free/categories/`；
  `{{ "" | relURL }}` → `/`；不要写 `{{ "/free/" | relURL }}`。
- `/free/` 下的页面必须显式带 `free/` 前缀；根门户 / 札记 / 关于用根路径。
- `/dsh/` 是另一个子站，必须写死绝对路径 `/dsh/`，不能吃本站前缀。
- Markdown 正文里**不能直接写 `{{ }}`**（Hugo 不解析 content 的模板语法，会原样输出）。
  需要数字就调短码：`{{</* n free */>}}`、`{{</* n dsh */>}}`、`{{</* n dshcats */>}}`、
  `{{</* n notes */>}}`、`{{</* n generated */>}}`、`{{</* n synced */>}}`（`layouts/shortcodes/n.html`）。
- 新增页面/组件后扫一遍：
  `grep -rhoE '(href|src)=/[A-Za-z][^ >"]*' public/`，只允许 `/free/`、`/blog/`、`/about/`、`/dsh/`
  与根静态资源（`/css/`、`/js/`、`/icons/`、`/favicon.svg` 等）。

## 环境

- `hugo v0.166.0+extended`（与 CI `.github/workflows/build.yml` 锁同版，别升）
- `python3` + `PyYAML`

## 命令

```bash
python3 scripts/validate.py          # 构建前闸门（资源数据）
python3 scripts/gen_resources.py     # data/resources.yaml → data/resources_active.yaml + content/free/resources + categories
python3 tools/dsh/build_data.py      # data/dsh/*.yaml → content/dsh/plugins/*.md + data/dsh/derived.json
python3 scripts/gen_portal_data.py   # 资源 + 插件 → data/portal.yaml（首页统计与精选）
python3 scripts/auto_expire.py       # 链接巡检自动下架演练（默认只读；--apply --deploy 才写入上线）
python3 scripts/ai_review.py         # AI 复核队列；--apply-decisions 只应用高置信决策
hugo --minify                        # 本地构建（baseURL 已是根域）
bash deploy/deploy.sh                # 部署（唯一上线路径，串起上面全部步骤 + 线上 24 项检查）
```

## 文件边界

| 文件 / 目录 | 规则 |
| --- | --- |
| `data/resources.yaml` | **唯一资源内容源**，手写（含 `checked_on` 与 `status` / `expires_on` / `expires_at` / `expired_on` / `expired_reason` 生命周期字段） |
| `logs/ai_review_log.jsonl` | AI 高置信写回的审计日志（只追加；不能放 `data/`，Hugo 会解析失败） |
| `data/resources_active.yaml` | `gen_resources.py` 产物，对外可见子集；Hugo 模板只读它 |
| `data/featured.yaml` | 首页精选清单，只存 slug / id |
| `data/portal.yaml` | `gen_portal_data.py` 产物，构建用 |
| `data/dsh/{plugins,categories,confusions,sources}.yaml` | **DSH 唯一内容源**，手写 |
| `data/dsh/{derived,entry_updated}.json`、`data/dsh/repo_stats.json` | `tools/dsh/` 产物，入库（线上构建不必装 Python） |
| `content/dsh/plugins/*.md` | `build_data.py` 产物，入库（与 DSH 原仓库口径一致） |
| `content/dsh/{_index,about,guide,privacy,confusions}.md` | 手写，入库 |
| `content/dsh/{tags,categories}/_index.md` | 手写 section 首页（占住 `/dsh/tags/`、`/dsh/categories/`），入库 |
| `content/free/resources/*.md`、`content/free/categories/*.md` | 生成物，**不入库** |
| `content/free/{resources,categories}/_index.md` | 手写 section 首页，**必须入库** |
| `content/blog/*.md` | 手写札记，入库 |
| `content/about.md` | 全站「关于本站」，入库 |
| `public/` | 构建产物，不入库 |

## 铁律（违反 = 事故）

1. **部署只走 `deploy/deploy.sh`，不经 GitHub；先上线再 push**（push 到 main 才触发 CI，Actions 延迟 2~3h）。
2. **`--delete` 只保留 `P .well-known/` 一条保护规则**：`/dsh/` 自 2026-12-03 起也是本仓库产物，原有的 `P dsh/` 已在合并上线确认后撤掉（撤之前必须先带保护跑一轮，顺序反了会一条命令删掉整个板块）。必须用 GNU rsync（`/opt/homebrew/bin/rsync`），macOS 自带 openrsync 会静默忽略 protect 规则。
3. **`/about/` 不能被旧路径 301 吃掉**：nginx 那条 `^/(resources|categories|submit|privacy|disclaimer)` 正则里已经删掉 about，别再写回去。
4. **不做核验状态机制**（`verify_status` 已删，勿再提）；资源失效直接删条目。
5. **只收官方原生免费资源**，批量扩充必须人工 filter。
6. **来源标注**：remark 不引公众号/自媒体作「核实」出处；统一 `official_url` / `rule_url` + `source_id`；额度一律标「以官网为准」。
7. **元信息唯一出口 = `layouts/partials/seo.html` + `partials/schema.html`**，别在 baseof 硬写 description。
8. **sitemap lastmod 由 `gen_resources.py`（资源）与 `tools/dsh/build_data.py`（插件）写进 front matter**；禁 `now()`，别开 `enableGitInfo`（资源 content 在 .gitignore，反而把 `.Date` 清零）。
9. **`content/free/{resources,categories}/_index.md` 必须入库**（.gitignore 只放行这两个 `_index.md`）；prune 的 keep 集合要含它们。
10. **首页与 `/free/` 首页不加载 AdSense**（`homePageAds=false`、`free_home` 标记）；详情 / 分类 / 札记页照常。
11. **stats 数字构建期静态渲染**（移动端 CLS 主因）；别改成客户端 JS 渲染。
12. **DSH 的 baseof 五份同内容**：Hugo 只按 `.Type` 找 baseof，板块用到的 type 有 5 个（dsh / plugins / confusions / plugin_tags / categories）。头尾都在 `layouts/partials/dsh/doc-head.html` 与 `doc-foot.html`，那五个文件各三行，改样式只动 partial。
13. **插件标签用 `plugin_tags` 而不是 `tags`**：`tags` 是札记的，permalink 绑在 `/blog/tags/`；一个 taxonomy 只有一套 URL 规则。新增分类/标签体系前先看 `config.toml` 的 `[taxonomies]` 三行注释。
14. **`/dsh/` 不投 Auto Ads**：主站 `params.adsense.enabled=true` 是给内容页的，DSH 的 baseof 只认 `fixed.enabled`，别把 `enabled` 的判断加回去，否则插件页会被自动插位。
15. **一套观感，不做板块专属皮肤**（2026-12-03 起）：四个板块共用页头、页脚、⌘K 面板、字体栈、栏宽（1240/22）、卡片与长文规范。
    新增样式先看 main.css 有没有现成的（`.btn .cat-card .taglist .page-hero .prose .fields`），没有再往 dsh.css 加，且只能用 `var(--color-*)` 别名引用颜色。
    反例（已删，勿复活）：DSH 自己的 `.site-header` / `.footer-grid` / `.btn` 定义 / `@font-face` / 搜索浮层。

## 扩充流程

`data/sources.yaml` → `scripts/discover.py`（产出 `inbox/candidates.json`）→ 人工写 `inbox/<批次>.yaml` → `scripts/ingest.py` 合入 `data/resources.yaml`。

## 图标

`static/icons/<slug>.png`（域名根 `/icons/`），缺图回退首字母色块。

## 对外口径

站点面向读者，**不写内部维护流程**：不出现数据文件名、脚本名、构建命令、字段结构。要写就写读者能自己验证的东西（收录范围、信息来源、统计口径、免责说明）。仓库内部文档（本文件、`deploy/`、`scripts/`）不受此限。
