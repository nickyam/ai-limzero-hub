---
title: dsh-mnemon（可组合记忆）
description: 给 DSH 的分层、可组合记忆系统：偏好与工作事实常驻，项目文档与长期证据按需检索，每轮能看到用了哪些记忆；另带可自我进化的 Skills 与可插拔的记忆 Provider。
type: plugins
categories:
- memory
plugin_tags: &id001
- 记忆
- 知识库
- 技能
- 可组合
weight: 1010
params:
  plugin:
    id: dsh-mnemon
    name: dsh-mnemon（可组合记忆）
    aliases:
    - mnemon
    - 记忆系统
    - 记忆空间
    category: memory
    status: community
    repo: https://github.com/omdsh-dev/dsh-mnemon
    install: dsh plugin --profile web add dsh-mnemon
    dsh_host: '>=0.2.0-rc.2 <0.2.1-0 || >=0.2.1-rc.1 <0.3.0-0'
    summary: 给 DSH 的分层、可组合记忆系统：偏好与工作事实常驻，项目文档与长期证据按需检索，每轮能看到用了哪些记忆；另带可自我进化的 Skills 与可插拔的记忆 Provider。
    features:
    - 三类记忆分层——运行时记忆（USER.md/MEMORY.md 每轮注入）、项目文档（先检索再按需读）、记忆空间（长期事实与实体关系按需召回）
    - 每轮回执可见：回复下方列出本轮读写了哪些文档与记忆，点一下在记忆系统里打开；回复下的脑形图标可把一条事实交给任务 Agent 去重、提炼后写入指定记忆空间
    - 策略可组合：默认分层策略常驻运行时记忆、其余按需读；另有通用、主动捕获、轻上下文、范围组合等策略，切换不搬数据
    - Skills 实验性组件：可管理 DSH 技能、从真实对话提炼更好的 SKILL.md 并回测后再采纳，市场可搜 skills.sh、GitHub 与发布 Agent Skills 索引的站点
    - 存储默认本地（Mnemon Native），另可接 OpenViking/Honcho/Mem0/Hindsight 等八类第三方 Provider，支持全局/按工作区/集中/指定目录存储与 ZIP 备份
    tags: *id001
    flag: 装完别把 bundle 里 cordis.patch.yml 的 insert 块手动复制进 profile——重复的 Mnemon 条目会让设置无法保存；第三方 Provider 默认关闭，启用后数据走各自服务，关掉组件不会删除记忆、换存储位置也不会搬数据，要迁移用 ZIP 备份；Skills 的自进化默认关闭、需在插件页手动打开，且源与策略是进程内 JS 非沙箱代码；RC1 宿主需 Node.js>=24.9.0。
    notes: 官方仓库 github.com/omdsh-dev/dsh-mnemon（MIT，main，package.json 0.5.57、engines node>=20，版本以官方仓库现值为准）。README 明确支持已发布的 DSH 0.2.2-rc.1、保留 0.2.1 RC 线与 0.2.0-rc.2，宿主适配区间见上。安装用 dsh plugin --profile web add dsh-mnemon，桌面端与 headless 同一个包（--profile headless add）；装完在侧栏打开记忆系统看各组件与 Provider 状态。记忆空间默认 Provider 是本地的 Mnemon Native，需另装 @mnemon-dev/mnemon CLI；其余 Provider 配置后才启用。
    repo_confirmed: true
    install_kind: plain
    dsh_host_label: 0.2.0-rc.2–0.2.1-0
    gh:
      stars: 1170
      forks: 85
      issues: 22
      language: TypeScript
      license: MIT
      pushed_at: '2026-11-29T18:32:57Z'
      archived: false
      slug: omdsh-dev/dsh-mnemon
      stars_label: '1170'
      forks_label: '85'
      pushed_date: '2026-11-29'
      stale: false
    entry_updated: '2026-11-30'
    category_label: 记忆与知识
    status_label: 社区
    weight: 1010
    url: /dsh/plugins/dsh-mnemon/
  generated: true
lastmod: '2026-11-30'
---

给 DSH 的分层、可组合记忆系统：偏好与工作事实常驻，项目文档与长期证据按需检索，每轮能看到用了哪些记忆；另带可自我进化的 Skills 与可插拔的记忆 Provider。
