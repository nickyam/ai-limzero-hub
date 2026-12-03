---
title: dsh-ads
description: 把 DeepSeek Harness 的 Web UI 变成 2005 年门户网站风格的恶搞广告插件：侧栏广告、对话内信息流、推理中途弹窗与抽奖转盘等一整套虚构广告 UI，纯娱乐。
type: plugins
categories:
- fun
plugin_tags: &id001
- 怀旧
- 界面
weight: 1010
params:
  plugin:
    id: dsh-ads
    name: dsh-ads
    category: fun
    status: community
    repo: https://github.com/Nagi-ovo/dsh-ads
    install: dsh plugin --profile web add github:Nagi-ovo/dsh-ads
    summary: 把 DeepSeek Harness 的 Web UI 变成 2005 年门户网站风格的恶搞广告插件：侧栏广告、对话内信息流、推理中途弹窗与抽奖转盘等一整套虚构广告 UI，纯娱乐。
    features:
    - 整套虚构 2005 门户广告 UI：侧栏广告条、对话内推荐信息流、角落弹窗、推理中途的抽奖转盘奖励门
    - 广告播放时延迟后续回答与工具调用的显示（模型在后台照常工作），可切回继续
    - 每广告位独立开关（设置 → 广告）；双语文案主题（中文：页游/财神；English：fake antivirus/actual gameplay）
    - 社区插件轮播：GitHub 带 dsh-plugin topic 且近两周更新的公开仓库会进入推荐位，点击打开真实仓库
    - 纯娱乐、内容全虚构，与 DeepSeek 或任何真实公司/产品无关
    tags: *id001
    flag: 社区整活项目，非官方；广告会延迟回答显示，正式工作场景慎用
    notes: README 声明：内容纯属虚构，与 DeepSeek 或任何真实公司无关；唯一网络请求是可选的「验证修复」点击后查询 GitHub Star（优先本地 gh/token，否则匿名 API）。
    repo_confirmed: true
    install_kind: git
    gh:
      stars: 736
      forks: 7
      issues: 0
      language: TypeScript
      license: BSD-3-Clause
      pushed_at: '2026-11-15T23:07:58Z'
      archived: false
      slug: Nagi-ovo/dsh-ads
      stars_label: '736'
      forks_label: '7'
      pushed_date: '2026-11-15'
      stale: false
    entry_updated: '2026-11-06'
    category_label: 娱乐与彩蛋
    status_label: 社区
    weight: 1010
    url: /dsh/plugins/dsh-ads/
  generated: true
lastmod: '2026-11-06'
---

把 DeepSeek Harness 的 Web UI 变成 2005 年门户网站风格的恶搞广告插件：侧栏广告、对话内信息流、推理中途弹窗与抽奖转盘等一整套虚构广告 UI，纯娱乐。
