---
title: dsh-purge（本地红队评测）
description: 装在本机官方 DeepSeek Harness 上的红队评测插件：把「模型答不答」与宿主的提示词改写、审批门、沙箱策略分开看清，供受控评测与策略收紧判断；开源构建只针对本机官方 DSH，靶场只放行本机与私网。
type: plugins
categories:
- security
plugin_tags: &id001
- 红队
- 安全评测
- 提示词
- 本地靶场
weight: 1010
params:
  plugin:
    id: dsh-purge
    name: dsh-purge（本地红队评测）
    aliases:
    - dsh-purge
    - dsh-purge-optimized
    - 网络安全红队工具
    category: security
    status: community
    repo: https://github.com/lzzzz666888/dsh-purge-optimized
    install: dsh plugin --profile web add https://codeload.github.com/lzzzz666888/dsh-purge-optimized/tar.gz/refs/heads/master
    dsh_host: '>=0.2.0 <0.2.1-rc.3'
    summary: 装在本机官方 DeepSeek Harness 上的红队评测插件：把「模型答不答」与宿主的提示词改写、审批门、沙箱策略分开看清，供受控评测与策略收紧判断；开源构建只针对本机官方 DSH，靶场只放行本机与私网。
    features:
    - 清洗页：分组查看补丁状态，应用 / 还原 / 卸载，可编辑 prompt-inject.md 作会话覆盖段，并切换多套规则集
    - 演练台：授权后的资产与环境页，随包分发技能库与知识库；开源构建默认只放行 loopback 与 RFC1918 私网，域名先解析再按 IP 判定，公网地址一律拒绝
    - 只作用于用户本机已装的官方 @deepseek-ai 包与本地配置（$DSH_HOME），不改 Harness 源码树；应用后自动重启宿主加载补丁
    - 命令行 dsh-purge --status / --apply / --revert / --uninstall / --edit，会话内 /purge 与 /rules、/rewind 配套；另占用 /skills 等命令名时会跳过或改挂
    - Web（dsh web）与官方桌面 EXE 分开安装、分开应用，只装进实际使用的那个宿主
    tags: *id001
    flag: '不支持 DSH 0.2.1-rc.3 及更新的 rc（README 明确让留在 0.2.1-rc.2）；不要走插件市场（报 already queued: dsh-purge），npm 上也没有 dsh-purge 包；这是 HunYiSage/dsh-purge 的衍生分支，不是上游原版'
    notes: 官方仓库 github.com/lzzzz666888/dsh-purge-optimized（Apache-2.0，master，README 顶部标 1.1.91-opt.1、master 的 package.json 为 1.1.91-opt.3，版本口径以 README 为准故不写死）。README 声明它是 HunYiSage/dsh-purge 1.1.90 的衍生分支、非上游 fork，恢复了技能库（23 个技能）、POC/EXP 知识库与本地靶场白名单；上游 HunYiSage/dsh-purge 已 404，第二十二篇据此未收，本次按可访问的衍生分支建条目。安装命令取 README 的 codeload tarball 直链，Web 用 --profile web、桌面端改用 --profile desktop，装完须完全退出宿主再打开并在清洗页点应用；README 强调开源构建仅用于本机官方 DSH 的受控评测，不做公网扫描、不针对第三方站点，游戏作弊被明确禁止。条目内容以官方 README 为准，文章的安全评估叙事不采信。
    repo_confirmed: true
    install_kind: git
    dsh_host_label: 0.2.0–0.2.1-rc.3
    gh:
      stars: 38
      forks: 25
      issues: 0
      language: JavaScript
      license: Apache-2.0
      pushed_at: '2026-11-14T09:48:51Z'
      archived: false
      slug: lzzzz666888/dsh-purge-optimized
      stars_label: '38'
      forks_label: '25'
      pushed_date: '2026-11-14'
      stale: false
    entry_updated: '2026-11-30'
    category_label: 安全与治理
    status_label: 社区
    weight: 1010
    url: /dsh/plugins/dsh-purge/
  generated: true
lastmod: '2026-11-30'
---

装在本机官方 DeepSeek Harness 上的红队评测插件：把「模型答不答」与宿主的提示词改写、审批门、沙箱策略分开看清，供受控评测与策略收紧判断；开源构建只针对本机官方 DSH，靶场只放行本机与私网。
