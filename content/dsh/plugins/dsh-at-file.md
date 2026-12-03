---
title: dsh-at-file
description: 给 DSH Web 界面加 Codex 风格 @文件 引用：输入框打 @ 搜工作区文件 / 目录，插入工作区相对路径引用而不粘贴全文内容。
type: plugins
categories:
- tool
plugin_tags: &id001
- '@文件'
- 指令
weight: 1030
params:
  plugin:
    id: dsh-at-file
    name: dsh-at-file
    category: tool
    status: community
    repo: https://github.com/FSMargoo/dsh-at-file
    install: dsh plugin --profile web add https://github.com/FSMargoo/dsh-at-file/archive/refs/tags/v0.7.0.tar.gz
    summary: 给 DSH Web 界面加 Codex 风格 @文件 引用：输入框打 @ 搜工作区文件 / 目录，插入工作区相对路径引用而不粘贴全文内容。
    features:
    - 输入框打 @ 打开工作区路径选择器，模糊搜索并插入文件 / 目录引用
    - 只插入路径引用标记，不打开文件、不读取内容（由 Agent 自身工具按需读取）
    - 支持文件名 / 正则过滤器，分全局与工作区两级
    - 可配置 maxIndexedFiles 索引上限与 ignoreDirs 忽略目录
    tags: *id001
    notes: README 提醒：官方 DSH 新版已内置 @file / @session 引用，新装建议优先用官方实现；本插件保留给已有环境，偶发维护。安装后重启 dsh web 使 Host 与客户端加载新版本。
    repo_confirmed: true
    install_kind: release
    gh:
      stars: 575
      forks: 37
      issues: 14
      language: JavaScript
      license: MIT
      pushed_at: '2026-09-01T01:00:35Z'
      archived: false
      slug: FSMargoo/dsh-at-file
      stars_label: '575'
      forks_label: '37'
      pushed_date: '2026-09-01'
      stale: false
    entry_updated: '2026-11-27'
    category_label: 工具与能力
    status_label: 社区
    weight: 1030
    url: /dsh/plugins/dsh-at-file/
  generated: true
lastmod: '2026-11-27'
---

给 DSH Web 界面加 Codex 风格 @文件 引用：输入框打 @ 搜工作区文件 / 目录，插入工作区相对路径引用而不粘贴全文内容。
