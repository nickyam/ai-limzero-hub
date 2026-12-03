---
title: dsh-routing-suite
description: 注入器 × 思维模式路由 × 分级模式的套装：含运行时注入器、任务感知推理模式路由预设与分级任务协议（含红队门与审计端点）。
type: plugins
categories:
- workflow
plugin_tags: &id001
- 模型路由
- 省成本
- 自动降级
weight: 1010
params:
  plugin:
    id: dsh-routing-suite
    name: dsh-routing-suite
    category: workflow
    status: community
    repo: https://github.com/yjh051108/dsh-routing-suite
    install: dsh plugin --profile web add github:yjh051108/dsh-routing-suite
    dsh_host: '>=0.1.0-rc.6 <0.2.0'
    summary: 注入器 × 思维模式路由 × 分级模式的套装：含运行时注入器、任务感知推理模式路由预设与分级任务协议（含红队门与审计端点）。
    features:
    - 运行时注入器：dev_* 工具全家桶（注入 / 热重载 / 侧挂转正 / 卸载 / 路由自愈）
    - 思维模式路由预设：router-standard（分类 persona + 完整 sections）/ router-spec（深度思考优先），按模型选 persona
    - 分级任务协议：会话级两级任务协议（脑暴对齐 → 规格化计划 → 打卡制 → 收官 → 终验，含红队门与审计端点）
    - 单仓库三件套：injector / preset / graded 直接入库，一键安装装配
    - 实测驱动：router-standard 预设 P1-P23 实测，含路由收敛与反稀释数据
    tags: *id001
    notes: DSH Target：>=0.1.0-rc.6 <0.2.0（已跟进 rc.8 / 0.1.1-rc.2 等）。
    repo_confirmed: true
    install_kind: git
    dsh_host_label: 0.1.0-rc.6–0.2.0
    gh:
      stars: 7029
      forks: 198
      issues: 181
      language: JavaScript
      license: MIT
      pushed_at: '2026-09-18T23:10:58Z'
      archived: false
      slug: yjh051108/dsh-routing-suite
      stars_label: '7029'
      forks_label: '198'
      pushed_date: '2026-09-18'
      stale: false
    entry_updated: '2026-11-29'
    category_label: 协作与工作流
    status_label: 社区
    weight: 1010
    url: /dsh/plugins/dsh-routing-suite/
  generated: true
lastmod: '2026-11-29'
---

注入器 × 思维模式路由 × 分级模式的套装：含运行时注入器、任务感知推理模式路由预设与分级任务协议（含红队门与审计端点）。
