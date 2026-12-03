---
title: petdex
description: 面向 Codex、Claude Code、DSH、Hermes、OpenCode、Gemini 等多平台的动画宠物公共画廊，一个命令安装宠物，桌面应用让宠物悬浮并随 Agent 活动实时反应。
type: plugins
categories:
- fun
plugin_tags: &id001
- 桌宠
- 画廊
- 跨平台
weight: 1010
params:
  plugin:
    id: petdex
    name: petdex
    category: fun
    status: community
    repo: https://github.com/crafter-station/petdex
    install: npx petdex install <slug>
    summary: 面向 Codex、Claude Code、DSH、Hermes、OpenCode、Gemini 等多平台的动画宠物公共画廊，一个命令安装宠物，桌面应用让宠物悬浮并随 Agent 活动实时反应。
    features:
    - 网页画廊：社区提交、评审与展示 Codex sprite 格式的动画宠物
    - CLI 一键安装：一条命令把任意宠物装到本机并送入对应 Agent
    - 桌面应用：宠物悬浮在屏幕上，随 coding agent 每次工具调用实时动画
    - 宠物包格式标准化：每个宠物是 pet.json + spritesheet，统一状态行（idle / running / waving …）
    - 社区提交：可通过网页或 CLI 提交自己的宠物，并管理个人收藏
    tags: *id001
    notes: 宠物为社区提交的粉丝作品，版权归提交者所有；Petdex 不主张任何底层 IP。源码 MIT，宠物素材按提交者声明许可。
    repo_confirmed: true
    install_kind: manual
    gh:
      stars: 4380
      forks: 217
      issues: 6
      language: TypeScript
      license: MIT
      pushed_at: '2026-11-22T04:19:23Z'
      archived: false
      slug: crafter-station/petdex
      stars_label: '4380'
      forks_label: '217'
      pushed_date: '2026-11-22'
      stale: false
    entry_updated: '2026-11-06'
    category_label: 娱乐与彩蛋
    status_label: 社区
    weight: 1010
    url: /dsh/plugins/petdex/
  generated: true
lastmod: '2026-11-06'
---

面向 Codex、Claude Code、DSH、Hermes、OpenCode、Gemini 等多平台的动画宠物公共画廊，一个命令安装宠物，桌面应用让宠物悬浮并随 Agent 活动实时反应。
