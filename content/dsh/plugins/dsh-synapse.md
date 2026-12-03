---
title: dsh-synapse
description: DSH 的可视化对话工作台，把同一工作区中的会话、追问和分支组织成一张可浏览、可拖拽、可缩放的地图，保留 DSH 原生会话作为唯一事实来源。
type: plugins
categories:
- ui
plugin_tags: &id001
- 画布
- 分支
- 非线性
weight: 1020
params:
  plugin:
    id: dsh-synapse
    name: dsh-synapse
    category: ui
    status: community
    repo: https://github.com/liangmianya/dsh-synapse
    install: dsh plugin --profile desktop add dsh-synapse
    dsh_host: '>=0.1.7-rc.2'
    summary: DSH 的可视化对话工作台，把同一工作区中的会话、追问和分支组织成一张可浏览、可拖拽、可缩放的地图，保留 DSH 原生会话作为唯一事实来源。
    features:
    - 对话地图：把连续追问、分支和不同会话放到同一张可操作的画布上
    - 保留真实分支：按 DSH 原生 fork 关系连接卡片，不制造另一套会话历史
    - 追问更顺手：选中回答中的文字可直接带入新的追问，常用补充词可编辑
    - 双向同步：在地图或 DSH 原生对话中切换会话，当前上下文保持一致
    - 过程不挡路：工具调用与结果按 callId 折叠进对应回答，只显示「工具 N」
    tags: *id001
    notes: 需 DeepSeek Harness >= 0.1.7-rc.2 与 Node.js >= 22.19.0。装前三个坑（第二十八篇深度文与官方 README 一致）：DSH 插件按 profile 分套装，桌面 App 与 dsh web 互不影响，装错不报错只是顶部不出「会话地图」开关，换 --profile 重装即可；版本是硬门槛但包内未声明约束、装时不会拦，进得去却行为不对先查版本别急着重装；一个 profile 只跑一个 dsh web，两实例共用同一份画布文件，最后写的会盖掉前面的。画布只存元数据/卡片布局/分支锚点、血缘仍取 DSH 原生 fork 关系，删掉画布不丢会话，但它不是备份。
    repo_confirmed: true
    install_kind: plain
    dsh_host_label: ≥0.1.7-rc.2
    gh:
      stars: 756
      forks: 74
      issues: 39
      language: JavaScript
      license: MIT
      pushed_at: '2026-11-24T08:45:25Z'
      archived: false
      slug: liangmianya/dsh-synapse
      stars_label: '756'
      forks_label: '74'
      pushed_date: '2026-11-24'
      stale: false
    entry_updated: '2026-11-30'
    category_label: 界面与体验
    status_label: 社区
    weight: 1020
    url: /dsh/plugins/dsh-synapse/
  generated: true
lastmod: '2026-11-30'
---

DSH 的可视化对话工作台，把同一工作区中的会话、追问和分支组织成一张可浏览、可拖拽、可缩放的地图，保留 DSH 原生会话作为唯一事实来源。
