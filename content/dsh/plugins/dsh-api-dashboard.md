---
title: dsh-api-dashboard
description: 在 Web GUI 输入框下方实时显示各平台 API 余额与本会话/子代理的 token 消耗估算，覆盖多家国内外平台；未开放余额接口的如实显示「未开放」、不伪造数字。
type: plugins
categories:
- billing
plugin_tags: &id001
- 余额
- 用量
- 多家平台
weight: 1010
params:
  plugin:
    id: dsh-api-dashboard
    name: dsh-api-dashboard
    category: billing
    status: community
    repo: https://github.com/133563825as-ai/dsh-api-dashboard
    install: dsh plugin --profile web add dsh-api-dashboard
    summary: 在 Web GUI 输入框下方实时显示各平台 API 余额与本会话/子代理的 token 消耗估算，覆盖多家国内外平台；未开放余额接口的如实显示「未开放」、不伪造数字。
    features:
    - 多平台余额：DeepSeek / 智谱 GLM / Kimi / MiniMax / OpenRouter 等，未开放余额接口的如实显示「未开放」、不伪造数字
    - 本会话与子代理消耗估算：按模型单价折算，混合币种分两段显示、不做汇率合并
    - 三层 UI：输入框下方的余额状态条 → 点开看板抽屉 → 点卡片看平台详情
    - 峰谷趣味计费与三色阈值灯：可自定义阈值，余额首次跌破预警线自动推送通知
    - 可选「大肥鱼」桌宠挂件（移植自鲸鱼挂件）与一键自更新
    tags: *id001
    notes: 深度绑定 DSH 客户端与宿主 API，只能在 DSH 里运行；未开放余额接口的平台如实显示「未开放」，不伪造数字。安装或维护前建议先读仓库 AGENTS.md。
    repo_confirmed: true
    install_kind: plain
    gh:
      stars: 27
      forks: 4
      issues: 4
      language: JavaScript
      license: MIT
      pushed_at: '2026-11-11T14:45:03Z'
      archived: false
      slug: 133563825as-ai/dsh-api-dashboard
      stars_label: '27'
      forks_label: '4'
      pushed_date: '2026-11-11'
      stale: false
    entry_updated: '2026-11-06'
    category_label: 模型与计费
    status_label: 社区
    weight: 1010
    url: /dsh/plugins/dsh-api-dashboard/
  generated: true
lastmod: '2026-11-06'
---

在 Web GUI 输入框下方实时显示各平台 API 余额与本会话/子代理的 token 消耗估算，覆盖多家国内外平台；未开放余额接口的如实显示「未开放」、不伪造数字。
