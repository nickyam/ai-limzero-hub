---
title: dsh-backup（数据备份）
description: 备份 DSH 用户数据（~/.dsh）：会话、配置、技能、凭据、插件配置等。从 git 装，无需构建步骤（产物已提交）。作者提到 npm 包在路上。
type: plugins
categories:
- tool
plugin_tags: &id001
- 备份
- 恢复
- 同步
weight: 1010
params:
  plugin:
    id: dsh-backup
    name: dsh-backup（数据备份）
    category: tool
    status: community
    repo: https://github.com/xiaoyuyu6420/dsh-backup
    install: dsh plugin --profile web add github:xiaoyuyu6420/dsh-backup
    summary: 备份 DSH 用户数据（~/.dsh）：会话、配置、技能、凭据、插件配置等。从 git 装，无需构建步骤（产物已提交）。作者提到 npm 包在路上。
    features:
    - 备份 ~/.dsh 全量用户数据：会话、配置、技能、凭据、插件配置
    - 支持定时备份与手动备份
    - 支持通过 GitHub 仓库进行版本化存储
    tags: *id001
    flag: npm 包在路上；GitHub 仓库 xiaoyuyu6420/dsh-backup；优先使用 Git 仓库 spec  install；pnpm minimumReleaseAge 策略备注
    repo_confirmed: true
    install_kind: git
    gh:
      stars: 49
      forks: 11
      issues: 7
      language: JavaScript
      license: MIT
      pushed_at: '2026-11-10T02:43:29Z'
      archived: false
      slug: xiaoyuyu6420/dsh-backup
      stars_label: '49'
      forks_label: '11'
      pushed_date: '2026-11-10'
      stale: false
    entry_updated: '2026-11-26'
    category_label: 工具与能力
    status_label: 社区
    weight: 1010
    url: /dsh/plugins/dsh-backup/
  generated: true
lastmod: '2026-11-26'
---

备份 DSH 用户数据（~/.dsh）：会话、配置、技能、凭据、插件配置等。从 git 装，无需构建步骤（产物已提交）。作者提到 npm 包在路上。
