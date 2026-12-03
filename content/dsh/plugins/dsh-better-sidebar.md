---
title: DSH Better Sidebar
description: 开放的侧边栏底座：在 DSH 里加一条原生右侧栏 + 自绘底部面板，把文件渲染 / 编辑、终端、侧边对话、Git、子代理等面板整合到一起，并通过 ctx.betterSidebar 服务向所有插件开放，第三方可注册新侧边栏页面。
type: plugins
categories:
- ui
plugin_tags: &id001
- 侧边栏
- Git
- 效率
weight: 1100
params:
  plugin:
    id: dsh-better-sidebar
    name: DSH Better Sidebar
    aliases:
    - DSH-better-sidebar
    - Better Sidebar
    category: ui
    status: community
    repo: https://github.com/omdsh-dev/DSH-better-sidebar
    install: dsh plugin --profile web add dsh-better-sidebar@latest
    dsh_host: '>=0.2.1'
    dsh_host_note: 插件版本要跟宿主对齐：DSH 0.2.2-rc.1+ 装 @0.30.1，0.2.1 线（含当前 latest）装 @0.28.2
    summary: 开放的侧边栏底座：在 DSH 里加一条原生右侧栏 + 自绘底部面板，把文件渲染 / 编辑、终端、侧边对话、Git、子代理等面板整合到一起，并通过 ctx.betterSidebar 服务向所有插件开放，第三方可注册新侧边栏页面。
    features:
    - 右侧栏 + 底部面板双工作台
    - 内置文件渲染/编辑、终端、侧边对话、Git、子代理页面
    - 开放 ctx.betterSidebar 服务，支持三方扩展注册新页面
    - 与 dsh-web-all 全家桶配合作为默认右侧面板
    tags: *id001
    flag: 需按 DSH 版本选对应插件版本
    notes: 安装前硬刷新浏览器（Cmd/Ctrl+Shift+R）。注意版本匹配：DSH 0.2.2-rc.1+ 用 @0.30.1；0.2.1 线（含当前 latest）需钉 @0.28.2；更老的 host 见 README 版本对照表——装错版本会触发版本拒绝错误。
    repo_confirmed: true
    install_kind: named
    dsh_host_label: ≥0.2.1
    gh:
      stars: 5351
      forks: 529
      issues: 218
      language: TypeScript
      license: MIT
      pushed_at: '2026-11-26T16:22:11Z'
      archived: false
      slug: omdsh-dev/DSH-better-sidebar
      stars_label: '5351'
      forks_label: '529'
      pushed_date: '2026-11-26'
      stale: false
    entry_updated: '2026-11-29'
    category_label: 界面与体验
    status_label: 社区
    weight: 1100
    url: /dsh/plugins/dsh-better-sidebar/
  generated: true
lastmod: '2026-11-29'
---

开放的侧边栏底座：在 DSH 里加一条原生右侧栏 + 自绘底部面板，把文件渲染 / 编辑、终端、侧边对话、Git、子代理等面板整合到一起，并通过 ctx.betterSidebar 服务向所有插件开放，第三方可注册新侧边栏页面。
