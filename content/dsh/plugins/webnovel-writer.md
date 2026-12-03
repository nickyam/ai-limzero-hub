---
title: webnovel-writer
description: Webnovel Writer 是一套面向长篇连载的网文辅助创作系统，用结构化的章节管理、角色 / 设定记忆与一致性审查，缓解 AI 写作中的遗忘与前后矛盾，支持 200 万字量级连载。
type: plugins
categories:
- content
plugin_tags: &id001
- 网文
- 长篇
- 角色记忆
weight: 1010
params:
  plugin:
    id: webnovel-writer
    name: webnovel-writer
    category: content
    status: community
    repo: https://github.com/lingfengQAQ/webnovel-writer
    install: dsh plugin add @linfengqaqtat/dsh-scriptor-full@8.4.2
    dsh_host: '>=0.2.2-rc.1 <0.3.0-0'
    summary: Webnovel Writer 是一套面向长篇连载的网文辅助创作系统，用结构化的章节管理、角色 / 设定记忆与一致性审查，缓解 AI 写作中的遗忘与前后矛盾，支持 200 万字量级连载。
    features:
    - 深度初始化与卷纲规划：分阶段搭骨架、设定集与总纲，再拆卷拆章补时间线
    - 章节创作流水线：备上下文 → 起草 → 多维审查 → 润色 → 记事实 → 自动备份，blocking 问题阻断
    - 质量审查：从爽点、一致性、节奏、OOC、连贯性、追读力等维度审查章节
    - 状态查询与项目学习：查询角色 / 伏笔 / 状态，把好用的写法沉淀进项目长期记忆
    - 只读可视化面板：浏览项目状态、实体关系图、章节内容与追读力数据
    tags: *id001
    notes: 本仓库 master 分支为 Claude Code 版（v6），其 README 给出的安装命令是 Claude Code 插件；DSH 版（v8 写作工作台，产品名 DSH Scriptor）的安装包名为 @linfengqaqtat/dsh-scriptor-full@8.4.2（主包 @linfengqaqtat/dsh-scriptor，另有 retrieval / companion 依赖包），DSH 兼容范围 >=0.2.2-rc.1 <0.3.0-0，详见其产品主页安装指南。
    repo_confirmed: true
    install_kind: named
    dsh_host_label: 0.2.2-rc.1–0.3.0-0
    gh:
      stars: 8087
      forks: 1303
      issues: 43
      language: Python
      license: GPL-3.0
      pushed_at: '2026-11-19T13:44:13Z'
      archived: false
      slug: lingfengQAQ/webnovel-writer
      stars_label: '8087'
      forks_label: '1303'
      pushed_date: '2026-11-19'
      stale: false
    entry_updated: '2026-11-30'
    category_label: 内容创作与办公
    status_label: 社区
    weight: 1010
    url: /dsh/plugins/webnovel-writer/
  generated: true
lastmod: '2026-11-30'
---

Webnovel Writer 是一套面向长篇连载的网文辅助创作系统，用结构化的章节管理、角色 / 设定记忆与一致性审查，缓解 AI 写作中的遗忘与前后矛盾，支持 200 万字量级连载。
