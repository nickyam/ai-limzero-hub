# 凌零集 | Limzero AI Hub

`ai.limzero.com` 的站点仓库。三个板块共用一套页头页脚、一份样式、一个站内搜索（⌘K）：

| 板块 | 回答的问题 | 是什么 |
| --- | --- | --- |
| **AI 资源清单**（`/free/`） | 有什么 | 面向国内开发者的免费 AI 开发资源导航：免费大模型 API、Token 额度、云服务器、托管与向量库、TTS / OCR 等 |
| **DSH 插件图谱**（`/dsh/`） | 装哪个 | DeepSeek Harness 插件中文索引，同名 / 近名 / 易错包名逐个标出 |
| **札记**（`/blog/`） | 值不值 | 长文：条款与实际额度的差距、工具之间的替代关系、长期使用的成本变化 |

- 纯静态：Hugo 构建 + 前端按需拉 `search-index.json` 做站内检索（无后端、无索引服务）+ YAML 数据文件
- **部署链路：本地构建 → rsync 直传阿里云 ECS**，不经 GitHub（GitHub 只做代码备份 + 数据校验 CI）
- 无任何后端 / 数据库 / 用户系统 / 第三方统计
- 仅展示官方原生免费资源，不做 API 中转、Token 分发、账号池

> 本站仅为第三方信息导航聚合，详见页脚「免责声明」。

---

## 架构与发布链路

2026-12-03 起是**单 Hugo 站、根域直接托管**。`/free/`、`/dsh/`、`/blog/` 都是 Hugo 的 section，
首页是 `layouts/index.html`，全站外壳在 `layouts/_default/baseof.html`。
DSH 插件图谱原先是独立仓库 `dsh-plugin-hub`，同一天并入本仓库（`content/dsh/` + `layouts/dsh/` 等），
现在只有一次构建、一次 rsync：

| 站点路径 | 内容 | 由谁维护 |
| --- | --- | --- |
| `/` | 门户首页（三板块入口 + 混排时间线 + 分类构成） | `layouts/index.html`，数据来自 `data/portal.yaml` |
| `/free/` | AI 资源清单：总览 / 分类 / 全部条目检索台 | `content/free/`，资源页由脚本生成 |
| `/blog/` | 札记：列表 / 文章 / 标签 | `content/blog/`、`layouts/blog/` |
| `/about/` | 全站「关于本站」 | `content/about.md` |
| `/dsh/` | DSH 插件图谱：首页 / 插件库 / 详情 / 分类 / 标签 / 易混名单 | `content/dsh/`，插件页由 `tools/dsh/build_data.py` 生成 |
| `/search-index.json` | ⌘K 站内搜索索引（构建期生成） | `layouts/index.searchindex.json` |

```
data/resources.yaml                   ← 资源唯一数据源（手工/流水线维护）
data/dsh/{plugins,categories,confusions,sources}.yaml   ← 插件唯一数据源
        ↓  scripts/gen_resources.py        （资源 → content/free/，构建期生成、不入库）
        ↓  tools/dsh/build_data.py         （插件 → content/dsh/plugins/，入库）
        ↓  scripts/gen_portal_data.py      （两边汇总 → data/portal.yaml）
        ↓  hugo --minify
public/                               ← 构建产物（不入库）
        ↓  rsync -e "ssh -i ~/.ssh/id_aliyun"
阿里云 ECS  .../sites/ai.limzero.com/index/
        ↓  OpenResty 容器
https://ai.limzero.com/
```

首页的选品在 `data/featured.yaml`，只存 slug / id，标题、额度、简介都从
`data/resources.yaml` 与插件页现取，所以首页数字不会与板块页脱节。

**发布 = 一条命令**（在本地跑，3 秒）：

```bash
bash deploy/deploy.sh
```

### GitHub 在本项目里的角色

| 角色 | 说明 |
|---|---|
| **保险箱** | 版本历史与备份。全部已核实条目的额度数据是本站最值钱的资产，务必定期 push |
| **数据体检 CI** | `build.yml` 每次 push 跑 `validate.py`，坏数据进不了 main |
| ~~部署通道~~ | **不参与**。Actions 只出 `public/` artifact 供人工抽查，不会推送到服务器 |

为什么不走 Actions 自动部署：本地直传 3 秒完成；绕道 GitHub 海外机房再回国内，链路长、失败点多，还得把服务器凭据托管到云端。Actions 另有 2~3 小时排队延迟，**不能作为"是否已上线"的判据**。

---

## 目录结构

```
ai-limzero-hub/
├── config.toml                 # Hugo 配置（baseURL、板块名、Slogan、SearchIndex 输出）
├── data/
│   ├── resources.yaml          # ★ 全部资源条目（唯一来源，编辑这里）
│   ├── resources_active.yaml   # gen_resources.py 产物：对外可见条目（勿手改）
│   ├── featured.yaml           # 首页/板块卡精选（只存 slug 与 id）
│   ├── portal.yaml             # 生成物：首页与板块的数字、分类、条目行
│   ├── sources.yaml            # 信源台账（扩充资源时的候选池，三层结构）
│   └── dsh/                    # ★ DSH 板块的数据（与上面平级、互不覆盖）
│       ├── plugins.yaml        #   插件条目唯一来源
│       ├── categories.yaml     #   13 个分类的 id / 名称 / 说明
│       ├── confusions.yaml     #   同名与易错包名名单
│       ├── sources.yaml        #   插件信源台账（不上站，只做 refs 校验）
│       └── {derived,entry_updated}.json + repo_stats.json   # 生成物，入库
├── inbox/                      # 待入库条目暂存区（candidates.json + 人工结构化 yaml）
├── content/
│   ├── _index.md               # 根门户首页的 front matter
│   ├── about.md                # 全站「关于本站」
│   ├── blog/                   # 札记（列表 + 每篇 markdown + tags 总览）
│   ├── dsh/                    # DSH 插件图谱 section
│   │   ├── _index.md           #   /dsh/ 板块首页（hero + 筛选 + 154 张卡）
│   │   ├── plugins/            #   插件库：_index.md 手写，其余 154 篇由脚本生成
│   │   ├── {about,guide,privacy,confusions}.md
│   │   └── {tags,categories}/_index.md   # 占住 /dsh/tags/、/dsh/categories/
│   └── free/                   # AI 资源清单 section
│       ├── _index.md           # /free/ 总览（layout: free-home）
│       ├── about.md            # 收录说明
│       ├── resources/          # 由脚本生成（gitignore，勿手改；_index.md 入库）
│       └── categories/         # 由脚本生成（gitignore，勿手改；_index.md 入库）
├── layouts/
│   ├── _default/baseof.html    # ★ 全站唯一外壳（页头 / 二级导航 / 页脚 / 搜索面板）
│   ├── index.html              # 门户首页六区块
│   ├── free-home.html          # /free/ 总览
│   ├── _default/section.html   # 全量检索台（服务端渲染筛选项）
│   ├── blog/                   # 札记列表 / 文章 / 标签总览
│   ├── resources/single.html   # 资源详情
│   ├── partials/               # header / footer / search-panel / seo / schema…
│   ├── partials/dsh/           # DSH 板块的 card/schema/ad/doc-head|foot（页头页脚已并入主站）
│   ├── dsh/                    # 板块首页、插件库列表、分类/标签索引（layout 指定）
│   ├── plugins/single.html     # 插件详情
│   ├── confusions/single.html  # 易混名单
│   ├── {plugin_tags,categories}/{term,terms}.html  # 两套 taxonomy
│   ├── shortcodes/n.html       # 正文里取数字用（Markdown 不解析 Hugo 模板）
│   └── index.searchindex.json  # ⌘K 搜索索引（全站唯一一份，site.js 消费）
├── assets/
│   ├── css/main.css            # ★ 全站唯一样式表：变量、页头页脚、卡片、长文、chroma
│   ├── css/dsh.css             # 插件板块组件层：变量全部别名到 main.css，只留卡片/筛选/速览
│   └── js/{site,cards,filters}.js + dsh-site.js
├── static/                     # robots.txt、favicon.svg、ads.txt、icons/
├── scripts/
│   ├── dev.py                  # ★ 本地开发服务器（校验+生成+构建+自动刷新）
│   ├── validate.py             # ★ 数据校验闸门（字段/枚举/slug 查重/域名查重）
│   ├── gen_resources.py        # YAML → content/free/resources + categories（构建期）
│   ├── gen_portal_data.py      # 资源 + 插件 → data/portal.yaml（首页统计与精选）
│   ├── discover.py             # 候选发现：扫 sources.yaml → inbox/candidates.json
│   ├── ingest.py               # 入库：inbox/*.yaml 校验后追加进 resources.yaml
│   ├── check_urls.py           # 链接检测：404/410 + 最终域名变更（只读）
│   ├── auto_expire.py          # 404/410 自动下架 + 到期隐藏 + 部署（默认演练）
│   ├── ai_review.py            # AI 复核队列 + 高置信决策写回 + 审计日志
│   ├── og-template.html        # 分享图模板
│   └── gen_og_image.sh         # 生成 static/og-image.png
├── tools/dsh/
│   ├── build_data.py           # ★ 插件 YAML → content/dsh/plugins/*.md + derived.json
│   ├── entry_updated.py        # 从 git 历史推算每个条目的「最后整理日期」
│   ├── check_repos.py          # 官方仓库可达性核对（只读）
│   └── fetch_repo_stats.py     # 抓 GitHub 星标 / 提交时间 → repo_stats.json
├── .github/workflows/build.yml # 构建并产出 public/ 产物
├── deploy/deploy.sh            # ★ 部署：本地构建 + rsync 同步到阿里云 ECS
├── nginx/ai.limzero.com.conf   # Nginx vhost 参考配置（容器内路径）
└── README.md
```

---

## 本地预览

开发阶段**只需一条命令**，改文件保存即自动重建 + 浏览器自动刷新：

```bash
pip install pyyaml            # 首次
python3 scripts/dev.py        # http://localhost:1313
```

脚本每轮自动执行：`gen_resources.py` → `hugo --minify` → 版本号 +1（页面轮询后自动刷新）。单次约 **1.5 秒**。

`/dsh/` 图谱首页的卡片小徽章（安装形态 / 官方发布 / 久未更新 / 分类）可直接点击筛选，条件与分类胶囊、搜索、宿主版本叠加并写进 URL；结果条上方出现可撤销的条件芯片。其他页面的同名徽章是带同一条件的 `/dsh/` 链接。前端显隐依赖 `assets/css/main.css` 的 `[hidden]{display:none !important}` 兜底，整卡点击委托也刻意放过 `a` 与 `button`，改样式时不要破坏这两条。

可选参数：

```bash
python3 scripts/dev.py --port 8080     # 换端口
python3 scripts/dev.py --no-open       # 不自动开浏览器
```

> **为什么不用 `hugo server`？**
> 本站搜索是「首次打开 ⌘K 时拉 `/search-index.json`」的纯静态检索，索引由 Hugo 构建期生成；资源数据由 `gen_resources.py` 从 YAML 生成；`hugo server` 不会自动跑生成器，导致详情页缺失、搜索无数据。`dev.py` 走真实产物路径，**本地搜索、筛选、详情页、404 与线上完全一致**。

**发布前**建议本地跑一次完整校验：

```bash
python3 scripts/gen_resources.py
python3 scripts/gen_portal_data.py
hugo --minify --baseURL https://ai.limzero.com/
python3 scripts/check_urls.py
```

---

## 部署到阿里云 ECS（ai.limzero.com）

站点为纯静态，服务器端只做「文件托管 + HTTPS」，**不需要任何后端运行时**。

### 一次性准备

| 项 | 说明 |
|---|---|
| 1Panel 建站 | 「网站 → 创建 → 静态网站」，主域名与**代号**都填 `ai.limzero.com`（代号决定目录落到 `.../sites/ai.limzero.com/index`，注意是 `index` 不是 `html`） |
| DNS 解析 | 阿里云万网（dns17/18.hichina.com）添加 A 记录 `ai.limzero.com` → ECS 公网 IP |
| 证书 | **只能 DNS-01**。备案 ECS 的 80 端口明文被透明劫持，HTTP-01 签发必然失败 |

### 日常发布

```bash
bash deploy/deploy.sh              # 校验 → 生成 → Hugo 构建 → rsync 同步 → 线上校验
bash deploy/deploy.sh --sync-only  # 产物已构建，只同步
```

脚本用 `rsync --delete` 把 `public/` 同步到服务器站点根目录，并用 filter **保护 `dsh/`**（另一个仓库部署的子站）与 `.well-known/`；源码与部署脚本不在 `public/` 里，自然不会上线。

### vhost 路径陷阱

`nginx/ai.limzero.com.conf` 由**容器内**的 OpenResty 读取，`root` 必须写容器内路径：

```
容器内：/www/sites/ai.limzero.com/index
宿主机：/opt/1panel/apps/openresty/openresty/www/sites/ai.limzero.com/index
```

宿主机 `.../www` 挂载为容器内 `/www`。写成宿主机路径会导致**全站 404**。

改完 vhost 后 reload OpenResty 容器使其生效。

### 手动 rsync 等价写法

日常用 `deploy/deploy.sh` 即可，下列是等价的裸命令（**要点在参数，漏一个就报错**）：

```bash
# 在本地执行，产物已由 hugo --minify 构建到 public/
rsync -az --delete \
  --filter='P dsh/' --filter='P dsh/***' --filter='P .well-known/' \
  -e "ssh -i ~/.ssh/id_aliyun -o StrictHostKeyChecking=no" \
  ./public/ \
  root@121.40.250.144:/opt/1panel/apps/openresty/openresty/www/sites/ai.limzero.com/index/
```

- **rsync 必须显式带 `-e "ssh -i ~/.ssh/id_aliyun"`** —— `ssh` 命令带 `-i` 不代表 rsync 会带上，漏了直接 `Permission denied (publickey)`
- **必须保护 `dsh/`** —— 站点根同时挂着另一个仓库的子站，`--delete` 没有 protect 规则会把它删掉
- ⚠️ **不需要**在 Actions 里加 `appleboy/ssh-action` 做自动部署 —— 本仓库默认不走那条路，理由见「架构与发布链路」

---

## 新增 / 修改资源

1. 打开 `data/resources.yaml`，按下方字段追加一条（或走上面的流水线，批量入库）；
2. 跑 `python3 scripts/validate.py` 确认字段与 slug 合规；
3. 跑 `python3 scripts/check_urls.py` 确认链接有效；
4. 跑 `python3 scripts/gen_resources.py` 重新生成页面；
5. 跑 `bash deploy/deploy.sh` 发布到线上（本地构建 + rsync 直传 ECS）；
6. 提交到 `main` 分支做版本备份（CI 会再跑一次校验，不过则红——但**不影响线上**，线上产物来自第 5 步）。

**字段规范**（每条资源）：

| 字段 | 说明 |
|---|---|
| `name` | 平台名称 |
| `type` | 分类：大模型API / AI编程助手 / AI观测·评测 / AI推理工具 / 免费API / 云服务器·容器 / 静态托管 / 存储·CDN / 后端·数据库 / 向量数据库 |
| `slug` | URL 片段，英文小写+中划线，全局唯一（重复会让详情页互相覆盖） |
| `added_on` | 收录日期 `YYYY-MM-DD`，**可选**；`ingest.py` 自动填当天。带该字段的条目在首页/分类页按日期倒序置顶，并在 `config.toml` 的 `newDays`（默认 30）天内显示 NEW 徽章。老条目不填，保持原顺序 |
| `checked_on` | 最后核验日期 `YYYY-MM-DD`，**可选**。巡检确认 `official_url` / `rule_url` 都正常时自动写入，详情页显示「最后核验」 |
| `status` | 生命周期状态，**可选**：`active`（默认）或 `expired`。标 `expired` 后对外自动隐藏，主库仍保留记录 |
| `expires_on` | 失效日期 `YYYY-MM-DD`，**可选**。次日 00:00 UTC 起自动对外隐藏，主库保留；适合按天截止的"限时免费"条目 |
| `expires_at` | 精确到期时间 ISO 8601，如 `"2026-12-04T18:00:00Z"`，**可选**。到点自动对外隐藏，适合有明确时分的限时窗口 |
| `expired_on` | 自动下架日期 `YYYY-MM-DD`，**可选**。由每日巡检判定 404/410 后写入，人工下架也可手填 |
| `expired_reason` | 下架原因，**可选**。自动下架时记录是哪个字段的哪个 URL 返回 404/410 |
| `model_name` | 模型名称（非大模型留空） |
| `free_type` | 新用户一次性 / 每日重置 / 每月重置 / 永久免费 / 学生专属 / 限时免费 |
| `quota` | 额度说明（token 数量、输入/输出是否分开） |
| `validity` | 有效期 |
| `need_realname` | 是否实名（是/否） |
| `openai_compatible` | 是否兼容 OpenAI 接口（是/否） |
| `access_note` | 访问备注（**必须标注**「国内可直连」或「需要特殊网络」，首页筛选依赖此字段） |
| `official_url` | 官方领取地址 |
| `rule_url` | 官方规则说明链接 |
| `remark` | 避坑备注（到期是否自动扣费、额度不结转、休眠/回收规则、地域限制等） |
| `source_id` | 可选：来源信源 id（对应 `data/sources.yaml`），便于溯源 |
| `tags` | 标签数组，如 `["国内可访问","免费商用"]` |

`/free/resources/` 的检索台会同时搜名称、模型、标签、分类、`quota`、`remark` 与 `validity`。这三个字段都是详情页读者可见内容，必须进索引，否则「免费额度」「100 美元」「1 年有效」这类查法会落空；只为省体积把它们剔除是不可接受的。

---

## 扩充资源：四段流水线

条目从几十条涨到上百条后，手工维护会崩。所以扩充走固定四段，每段一个脚本，**任何一段都能单独跑**：

```
① 发现            ② 结构化            ③ 校验              ④ 入库
discover.py  →   人工/AI 写 yaml  →  validate.py   →   ingest.py
候选清单          inbox/*.yaml        闸门（失败即停）    追加进主库
```

### ① 候选发现

信源登记在 `data/sources.yaml`，分三层：**开源聚合池**（量大但混杂）、**厂商官方**（权威但需逐个找）、**中文内容源**（贴合国内但需核验）。

```bash
python3 scripts/discover.py --list                  # 看信源台账
python3 scripts/discover.py                         # 扫所有 enabled 的信源
python3 scripts/discover.py --source free-for-dev --section "Generative AI"
```

输出 `inbox/candidates.json`，每条带 `section / name / url / host / desc / suspect_dup`（是否疑似已收录）。

> ⚠️ 发现**只负责找**，不做判断、不写主库。聚合池里混着大量非官方中转、账号池、纯试用，必须人工过滤——这是本站「只收官方原生资源」的底线。

### ② 结构化

从候选里挑出真正要收的，写成 `inbox/<批次>.yaml`。格式与 `resources.yaml` 单个条目完全一致，额外多一个 `source_id`（指向 `sources.yaml` 的 id，用于溯源）。

一个文件可放多条（顶层是列表），也可以只放一条。

### ③ 校验（闸门）

`scripts/validate.py` 是整条流水线的守门人，同时挂在 **CI 构建前** 和 **dev.py 每轮重建前**，不通过就中止：

| 检查项 | 级别 |
|---|---|
| 必填字段缺失（13 个字段） | ERROR |
| `slug` 格式不合规 / 重复（详情页会互相覆盖） | ERROR |
| `free_type` / `need_realname` / `openai_compatible` 枚举非法 | ERROR |
| `access_note` 未声明「国内可直连 / 需要特殊网络」 | ERROR |
| URL 非 http(s) 或解析不出域名 | ERROR |
| `quota` 过短或含 TODO 占位符 | ERROR |
| 名称重复、同域名多条目（可能是重复收录） | WARN |
| 未知分类（可能是错别字） | WARN |

```bash
python3 scripts/validate.py              # 人类可读
python3 scripts/validate.py --quiet      # 只报错（CI / dev.py 用）
python3 scripts/validate.py --strict     # WARN 也算失败
```

### ④ 入库

```bash
python3 scripts/ingest.py --dry-run      # 先看会追加什么
python3 scripts/ingest.py                # 追加进 data/resources.yaml
python3 scripts/validate.py && hugo --minify --baseURL https://ai.limzero.com/
python3 scripts/check_urls.py            # 新链接有效性
```

`ingest.py` 只做**追加**，不重排、不改动已有条目和注释。校验不过的条目整体跳过、不写文件。

入库并确认无误后，把 `inbox/` 里对应的 yaml 删掉（或移走归档）——它是暂存区，不是历史库。

---

## 下架失效资源（自动 + AI 复核）

免费层政策随时会变。退出路径都**不直接删主库记录**，且必须区分三类：

1. **活动 / 限时到期**：条目写 `expires_on` 或 `expires_at`。到点只对外隐藏，详情页被清理，首页计数、精选、最近更新和搜索索引同步减少；**不改 `status`、不写失效原因**。每日巡检发现首次到期时会触发一次部署。
   巡检确认 `official_url` / `rule_url` 全部正常时，会给条目写 `checked_on`（缺失或超过 30 天未核验才刷新），详情页据此显示「最后核验」；不编造旧条目的 `added_on`。
2. **链接失效**：每日 09:30 巡检 `official_url` / `rule_url`。明确返回 **404/410** 的条目先记证据，**连续命中两次且间隔 ≥6 小时**（或累计 3 次且跨 ≥3 天）才自动写入 `status: expired`、`expired_on`、`expired_reason`，随后完整部署并提交（**不 push**）。单次命中只告警、不下架；链接恢复即清零证据。证据留在 `reports/dead_link_hits.json`（本地留档，不入库），避免 CDN 回源失败 / WAF 抽风造成误伤。
3. **域名变更 / 免费档状态存疑**：最终落地域名变化、403/401/429/超时/SSL、页面还在但政策变了，都进 `scripts/ai_review.py` 产出的 AI 复核队列。AI 读官网、定价页、文档、公告与落地页；**高置信**才写回主库并部署，**中低置信**留在队列下轮复查，不回抛人工确认。

AI 复核的高置信动作只有三种：

- `expire`：官网/公告明确关停或免费档取消，或原产品域名永久跳到另一产品且原服务不存在。
- `update_url`：同公司产品改名、域名迁移到新官方入口。
- `set_field`：官网明确改了名称、额度口径、有效期或说明文字。

自动处理的安全边界：

- `expires_on` / `expires_at` 到期只隐藏，不写 `status: expired`；避免把“活动结束”误写成“官网链接失效”。
- 404/410 单次命中不直接下架；必须隔 ≥6 小时再命中一次，或累计 3 次跨 ≥3 天。同一天反复手动跑不会刷次数。
- 403/401/429/超时/SSL 不直接下架；先由 AI 复核证据，避免把 WAF 拦截或网络抖动误判成失效。
- AI 中低置信不写主库，队列本地留在 `reports/ai_review_queue.json`（不入库）；高置信写回同时追加 `logs/ai_review_log.jsonl` 留审计（不能放 `data/`，否则 Hugo 会把它当数据文件解析而构建失败）。
- 工作区不干净时停止，不把无关改动一起提交。
- 部署失败会还原 `data/resources.yaml`、生成产物与 404 命中证据，不留半截状态。
- 备份保留在系统临时目录，日志里会打印路径；主库记录始终保留，恢复只需去掉 `status: expired` 并重建。

对外可见子集写在 `data/resources_active.yaml`，由 `scripts/gen_resources.py` 生成，Hugo 模板、门户数据和链接巡检都读这份；**不要手工编辑**。

手动演练 / 手动执行：

```bash
python3 scripts/auto_expire.py                       # 404/410 与到期项只读演练
python3 scripts/auto_expire.py --apply --deploy      # 404/410 下架或到期隐藏 + 部署 + 提交

python3 scripts/ai_review.py                         # 生成 AI 复核队列
python3 scripts/ai_review.py --record-review d.json  # 把 AI 判定/证据/置信度写回队列
python3 scripts/ai_review.py --apply-decisions d.json --deploy  # 仅高置信写回 + 部署 + 提交
```

如果确认是永久下线、连记录也不保留，才从 `data/resources.yaml` 删除整条并重新构建；旧详情页会随生成器清理变成 404。

---

## 合规与边界

- 不开发 API 中转、Token 分发、账号池、充值、交易、代理转发
- 不做用户注册 / 登录 / 后台 / 站内评论
- 不收录共享账号、接码、破解、绕过厂商限制内容
- 无后端、无数据库、无广告、无弹窗、无第三方统计
- 文案统一使用【免费额度 / 免费套餐 / 试用额度】
