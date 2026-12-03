---
title: 技能调用报告
description: DSH 面板插件：统计每轮对话实际用到了哪些 skill，并让你在应用内直接安装、更新、停用、删除 skill。
type: plugins
categories:
- tool
plugin_tags: &id001
- 可观测
- Skill
weight: 1010
params:
  plugin:
    id: skill-report
    name: 技能调用报告
    category: tool
    status: community
    repo: https://github.com/VDERR/dsh-echocat-skill-panel
    install: dsh plugin --profile web add dsh-echocat-skill-panel
    summary: DSH 面板插件：统计每轮对话实际用到了哪些 skill，并让你在应用内直接安装、更新、停用、删除 skill。
    features:
    - 输入框上方横栏 + 左栏图标 + 中栏面板，共用一份数据，展示每轮用到 / 未用 / 调用次数统计
    - 判定不依赖模型自觉：从会话事件流推导本轮调了哪些 skill（模型自动、手动 /name、或没用）
    - 面板内直接安装 / 更新 / 停用 / 删除 skill（同名先备份再替换，删除进备份目录不硬删）
    - 安装来源写入 skill 的 .echocat.json（地址 / 分支 / commit / 内容指纹），支持更新检查
    - 一键「引用」把 /name 追加进输入框；中文显示名写 meta.yaml
    tags: *id001
    notes: 本条目对应仓库 dsh-echocat-skill-panel（依 README 整理；原文章仅以「技能调用报告」中文名提及）。README 提醒装完需重启 DSH Desktop Beta——host 半端在 boot 时快照进内存。
    repo_confirmed: true
    install_kind: plain
    gh:
      stars: 8
      forks: 0
      issues: 1
      language: JavaScript
      license: MIT
      pushed_at: '2026-09-24T10:38:21Z'
      archived: false
      slug: VDERR/dsh-echocat-skill-panel
      stars_label: '8'
      forks_label: '0'
      pushed_date: '2026-09-24'
      stale: false
    entry_updated: '2026-11-06'
    category_label: 工具与能力
    status_label: 社区
    weight: 1010
    url: /dsh/plugins/skill-report/
  generated: true
lastmod: '2026-11-06'
---

DSH 面板插件：统计每轮对话实际用到了哪些 skill，并让你在应用内直接安装、更新、停用、删除 skill。
