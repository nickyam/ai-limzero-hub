# AGENTS.md — 拾零集（ai-limzero-hub）

凌零集（`ai.limzero.com`）旗下的免费 AI 资源子站，Hugo 静态站，部署在 `/free/`。给 AI 协作者（和隔一段时间回来的自己）的执行说明。

命名口径（2026-11-30 定）：`ai.limzero.com` = **凌零集 · Limzero AI Hub**（母品牌，只放门户页）；`/free/` = **拾零集 · Limzero Free Hub**（本仓库）；`/dsh/` = **DSH 插件图谱**（另一个仓库）。三个名字不要混用，站名由 `config.toml` 的 `siteName` / `siteEn` 驱动，模板里不要硬编码。

## 站点结构（2026-11-29 起）

ai.limzero.com 不再是单站，根目录只放一张门户页：

| 路径 | 内容 | 归属 |
| --- | --- | --- |
| `/` | 首页：两个子站的分类构成 + 精选条目 | `portal/index.html`，**由 `scripts/gen_portal.py` 生成** |
| `/blog/` | 笔记：文章列表 + 每篇一页 | `portal/blog/`，**由 `scripts/gen_blog.py` 生成** |
| `/free/` | 拾零集（免费资源导航） | **本仓库**，Hugo 产物 |
| `/dsh/` | DSH 插件图谱 | `dsh-plugin-hub` 仓库单独部署 |

🔴 **首页是产物，不要手改**：改文案/样式去 `scripts/portal-template.html`，改选哪几条去
`portal/featured.yaml`（只存 slug / id，标题简介额度全部从数据源现取），然后跑
`python3 scripts/gen_portal.py`。直接改 `portal/index.html` 会在下次生成时被覆盖。

- 首页要取材于 `../dsh-plugin-hub`（插件库），`deploy.sh` 里 `DSH_DIR` 默认指向同级目录，可用环境变量覆盖。
- 生成失败不会中断部署，会沿用仓库里现有的 `portal/index.html`；所以改完模板务必**看一眼构建日志里的那行 ✅**。

## 笔记（/blog/）

发一篇文章只要三步，页面结构、SEO 标签、sitemap 都由生成器负责：

1. 正文写到 `portal/blog/posts/<slug>.md`，`<slug>` 就是 URL 段（`/blog/<slug>/`，定下别再改）。
2. 在 `portal/blog/posts.yaml` 里加一条元数据（title / summary / date / tags / source_*）。
3. 跑 `python3 scripts/gen_blog.py`，产出 `portal/blog/<slug>/index.html`、列表页与 `sitemap.xml`。

- Markdown 只支持一个小子集（`##`、`###`、`-`、`1.`、`>`、`|---|---|` 表格、`---`、`**粗体**`、`` `代码` ``、`[文字](链接)`），
  正文里**不能写原始 HTML** —— 渲染器先转义再套格式。要加新语法先改 `gen_blog.py` 的渲染器，别在 md 里硬塞标签。
- 段落**一行写完**，不要手动折行：渲染器把同段的多行拼成一句，中文折行会多出空格。
- `source_*` 已废弃（2026-12-02 用户定）：笔记页不写出处框，改写稿按本站文章对待。别再往 posts.yaml 里加回这几个字段。
- 样式在 `scripts/blog.css`，构建时内联进页面（不额外发请求，也不会有缓存旧版的问题）。
- 标签自动生成页面：`/blog/tags/`（总览）+ `/blog/tags/<tag>/`（该标签下的文章），slug 规则与
  `/free/categories/` 一致——中文直接做目录名，链接里百分号编码。**文章不足 3 篇的标签页设 `noindex,follow`
  且不进 sitemap**（避免薄内容），满 3 篇自动转正，不用手工干预。
- 列表项的标题链接用 `::after` 铺满整行（点哪都能进文章），标签是独立链接，所以条目**不能**包在 `<a>` 里，
  否则会嵌套锚点。
- 🔴 `blog/` 是唯一允许 `rsync --delete` 的目录（全是生成产物，删文章时线上才跟着消失）；
  这条规则只能限定在 `blog/` 这一层，扩到站点根就会把 `free/` 和 `dsh/` 一起删掉。

🔴 **路径铁律**

- `baseURL` 必须带 `/free/` 尾巴（`config.toml`、`deploy.sh`、CI 三处都要一致）。
- 模板里所有站内链接一律写成 `{{ "categories/" | relURL }}` —— **参数不能带前导斜杠**。
  实测 Hugo 0.166：`{{ "/categories/" | relURL }}` 会**原样返回** `/categories/`，前缀直接丢失；
  `{{ "" | relURL }}` 才是 `/free/`（想要首页就用它，别用 `"/"`）。
- 唯一例外是 `/dsh/`：它挂在域名根下，必须写死绝对路径，不能吃 `/free/` 前缀。
- 新增页面/组件后，用 `grep -rhoE '(href|src)=/[A-Za-z][^ >"]*' public/` 扫一遍，
  结果里只允许出现 `/free/` 和 `/dsh/` 两种前缀。

## 环境
- `hugo v0.166.0+extended`（与 CI `.github/workflows/build.yml` 锁同版，别升）
- `python3` + `PyYAML`（`scripts/*.py` 依赖）

## 命令
```bash
python3 scripts/gen_resources.py   # data/resources.yaml → content/*.md + front matter（含 sitemap lastmod）
python3 scripts/validate.py        # 构建前闸门
hugo --minify                      # 本地构建
bash deploy/deploy.sh              # 部署（唯一上线路径，rsync 到 ECS，不经 GitHub）
```

## 文件边界
| 文件 / 目录 | 规则 |
| --- | --- |
| `data/resources.yaml` | **唯一内容源**，手写 |
| `data/sources.yaml` | 候选源台账（`discover.py` 输入） |
| `content/resources/*.md`、`content/categories/*.md` | `gen_resources.py` 生成，**不入库** |
| `content/{resources,categories}/_index.md` | 手写 section 首页，**必须入库** |
| `inbox/candidates.json` | `discover.py` 产物，不入库 |
| `public/` | 构建产物，不入库 |

## 铁律（违反 = 事故）
1. **部署只走 `deploy/deploy.sh`，不经 GitHub；先上线再 push**（push 到 main 才触发 CI，Actions 延迟 2~3h）。
2. **不做核验状态机制**（`verify_status` 已删，勿再提）；资源失效直接删条目。
3. **只收官方原生免费资源**，批量扩充必须人工 filter。
4. **来源标注**：remark 不引公众号/自媒体作「核实」出处；统一 `official_url` / `rule_url` + `source_id`；额度一律标「以官网为准」。
5. **元信息唯一出口 = `layouts/partials/seo.html` + `partials/schema.html`**，别在 baseof 硬写 description。
6. **sitemap lastmod 由 `gen_resources.py` 写进 front matter**；禁 `now()`，别开 `enableGitInfo`（content 在 .gitignore，反而把 `.Date` 清零）。
7. **`content/{resources,categories}/_index.md` 必须入库**（.gitignore 用 `/content/*` + `!_index.md`）；prune 的 keep 集合要含它们，否则 CI 侧这两个页标题退化成英文目录名。
8. **首页不加载 AdSense**（`homePageAds=false`）：移动 UA 会被插 12 个广告位、首卡推到 797px；详情 / 分类页照常。
9. **stats 数字构建期静态渲染**（移动端 CLS 主因）。首卡基线 369px（改前 1288px），别回退成客户端 JS 渲染。

## 扩充流程
`data/sources.yaml` → `scripts/discover.py`（产出 `inbox/candidates.json`）→ 人工写 `inbox/<批次>.yaml` → `scripts/ingest.py` 合入 `data/resources.yaml`。

## 图标
`static/icons/<slug>.png`，缺图回退首字母色块。
