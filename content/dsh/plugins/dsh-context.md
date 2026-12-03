---
title: dsh-context
description: 一站式 DeepSeek Harness 上下文可视化插件，提供 Context 面板、浏览器、侧栏与命令，透视上下文的组成、演进、压缩与多 Agent 协作。
type: plugins
categories:
- workflow
plugin_tags: &id001
- 上下文
- 可观测
- 诊断
weight: 1090
params:
  plugin:
    id: dsh-context
    name: dsh-context
    category: workflow
    status: community
    repo: https://github.com/bowenliang123/dsh-context
    install: dsh plugin --profile web add dsh-context
    dsh_host: '>=0.2.0-rc.2'
    summary: 一站式 DeepSeek Harness 上下文可视化插件，提供 Context 面板、浏览器、侧栏与命令，透视上下文的组成、演进、压缩与多 Agent 协作。
    features:
    - 上下文洞察页面：跨会话总览的一级侧边栏面板，含 KPI 栏、活动热力图、汇总组成环形图与会话卡片
    - Context 标签页：上下文统计、组成、逐请求趋势、事件、文件活动与命令执行的仪表板
    - Fleet 标签页：Agent 家族专页，当前 Agent、父级与每个子 Agent 实时卡片呈现
    - Context 面板：右侧边栏标签页，聊天旁打开并含 Agent 网络
    - /context 命令：斜杠命令显示当前上下文组成与近期演变
    tags: *id001
    notes: 需 @deepseek-ai/dsh 0.2.0-rc.2 及以上（各版本支持见 docs/compatibility.md）；数值采用 dsh 自身 Token 计量投影，与内置计量器一致。UI 支持简中 / 英 / 日等多语言（切换需 dsh 0.2.2+）。
    repo_confirmed: true
    install_kind: plain
    dsh_host_label: ≥0.2.0-rc.2
    gh:
      stars: 5536
      forks: 250
      issues: 3
      language: TypeScript
      license: Apache-2.0
      pushed_at: '2026-11-26T09:48:04Z'
      archived: false
      slug: bowenliang123/dsh-context
      stars_label: '5536'
      forks_label: '250'
      pushed_date: '2026-11-26'
      stale: false
    entry_updated: '2026-11-29'
    category_label: 协作与工作流
    status_label: 社区
    weight: 1090
    url: /dsh/plugins/dsh-context/
  generated: true
lastmod: '2026-11-29'
---

一站式 DeepSeek Harness 上下文可视化插件，提供 Context 面板、浏览器、侧栏与命令，透视上下文的组成、演进、压缩与多 Agent 协作。
