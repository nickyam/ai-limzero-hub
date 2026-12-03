---
title: dsh-web-search-pro
description: DSH 的增强型网页搜索插件：多引擎与平台来源统一成「证据包」返回，常驻上下文只有两个工具；SQLite + LRU 双层缓存让查过的东西可复用。
type: plugins
categories:
- tool
plugin_tags: &id001
- 搜索
- 证据包
- 缓存
- 多引擎
weight: 1010
params:
  plugin:
    id: dsh-web-search-pro
    name: dsh-web-search-pro
    aliases:
    - 网页搜索增强
    - Web Search Pro
    category: tool
    status: community
    repo: https://github.com/anweat/dsh-web-search-pro
    install: dsh plugin --profile web add dsh-web-search-pro@0.2.4
    dsh_host: '>=0.2.0-0 <0.2.3-0'
    dsh_host_note: 0.2.4 只支持 0.2.0 / 0.2.1 / 0.2.2 三条线的 rc 段，DSH 0.3.x 不能用
    summary: DSH 的增强型网页搜索插件：多引擎与平台来源统一成「证据包」返回，常驻上下文只有两个工具；SQLite + LRU 双层缓存让查过的东西可复用。
    features:
    - 证据包模式：给 search.run 一句任务目标，返回按需求评分后的摘录和未满足的缺口，不是一串结果列表，上下文占用更少
    - 多引擎 + 平台：ddg / bing / Exa / Jina 加 GitHub、B站、YouTube、小红书、知乎、Reddit、X、RSS，统一探测、冷却与回退
    - 两个常驻工具：web_index（目录）→ web_call（执行），27 个动作按需披露，约 800 字符常驻
    - 持久化：SQLite + 内存 LRU 双层缓存、查询历史、可再导入的站点提取规则
    - 可视化设置卡片管搜索顺序、Key、自定义 CLI 与评分模型；agent 的改动以覆盖层出现，可一键采纳或撤销
    - 需要登录的平台走 opencli 复用日常 Chrome 登录态，插件本身不弹登录窗、不读 Cookie
    tags: *id001
    flag: 宿主版本要求窄：0.2.4 只支持 0.2.0/0.2.1/0.2.2 三条线的 rc 段（到 0.2.3-0 之前）；DSH 0.3.x 不能用。需要浏览器渲染页时要连同 @anweat/dsh-browser@0.2.3 一起装，两者都必须是 profile 的直接依赖
    notes: 官方仓库 github.com/anweat/dsh-web-search-pro（默认分支 master），npm 包 dsh-web-search-pro latest 0.2.4。README 的安装时间是 0.2.4；文章作者装的是 0.2.3 并被 DSH 版本护栏拦下、用 allow-version 显式豁免——这是作者实机口径，按「以 README 为准」本条安装命令写 0.2.4，不照抄豁免。ddg / bing 免 Key 开箱可用；DeepSeek 搜索按请求计费，不想用就在 sources.disabled 里写 deepseek。
    repo_confirmed: true
    install_kind: named
    dsh_host_label: 0.2.0-0–0.2.3-0
    gh:
      stars: 92
      forks: 8
      issues: 4
      language: TypeScript
      license: MIT
      pushed_at: '2026-11-25T11:59:53Z'
      archived: false
      slug: anweat/dsh-web-search-pro
      stars_label: '92'
      forks_label: '8'
      pushed_date: '2026-11-25'
      stale: false
    entry_updated: '2026-11-29'
    category_label: 工具与能力
    status_label: 社区
    weight: 1010
    url: /dsh/plugins/dsh-web-search-pro/
  generated: true
lastmod: '2026-11-29'
---

DSH 的增强型网页搜索插件：多引擎与平台来源统一成「证据包」返回，常驻上下文只有两个工具；SQLite + LRU 双层缓存让查过的东西可复用。
