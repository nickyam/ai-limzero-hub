---
title: runtime36
description: 把 Obsidian / Markdown 笔记库作为 Agent 的持久知识库：每日封存与蒸馏，用简短名词精准定位经验页面，让 Agent 跨会话记住已做的决策与沉淀的方法。
type: plugins
categories:
- memory
plugin_tags: &id001
- 记忆
- Obsidian
- 知识库
weight: 1010
params:
  plugin:
    id: runtime36
    name: runtime36
    aliases:
    - KRouter
    category: memory
    status: community
    repo: https://github.com/398894496-arch/KRouter
    install: dsh plugin --profile web add github:398894496-arch/runtime36
    summary: 把 Obsidian / Markdown 笔记库作为 Agent 的持久知识库：每日封存与蒸馏，用简短名词精准定位经验页面，让 Agent 跨会话记住已做的决策与沉淀的方法。
    features:
    - 每日封存与蒸馏：自动按日记录工作，再把日志蒸馏成可复用的方法，绝不自动覆盖原始日志
    - 两步晋升：五天关卡通过后当天写入暂定方法，下次类似任务询问采纳，采纳后才转活跃
    - 锁定式检索：简短名词直接映射到目标页面（双 SHA-256），无向量库、无邻居引用
    - 分层协议：L1 日志 / L2 蒸馏 / L3 晋升 / L4 锁定，支持 Cursor、Codex、Claude Code 与 DSH
    - 三层验证：实现、对比（lock vs neighbor）、作者自报严格分离
    tags: *id001
    notes: 上游仓库现已将项目重命名为 KRouter，README 主推通过 bootstrap 脚本安装（而非 dsh plugin add），并强调面向 Claude Code / Codex / Cursor 的 MCP 记忆；核心仍是把 Obsidian/Markdown 笔记库作为 Agent 持久记忆。安装前请先读仓库 README 确认当前 DSH 安装方式。
    repo_confirmed: true
    install_kind: git
    gh:
      stars: 78
      forks: 12
      issues: 13
      language: Python
      license: MIT
      pushed_at: '2026-11-19T02:07:56Z'
      archived: false
      slug: 398894496-arch/KRouter
      stars_label: '78'
      forks_label: '12'
      pushed_date: '2026-11-19'
      stale: false
    entry_updated: '2026-11-19'
    category_label: 记忆与知识
    status_label: 社区
    weight: 1010
    url: /dsh/plugins/runtime36/
  generated: true
lastmod: '2026-11-19'
---

把 Obsidian / Markdown 笔记库作为 Agent 的持久知识库：每日封存与蒸馏，用简短名词精准定位经验页面，让 Agent 跨会话记住已做的决策与沉淀的方法。
