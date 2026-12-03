---
title: DSH-X
description: DSH 的第三方桌面启动器：启动项与多实例，版本、插件、整合包、MCP 和技能管理；只负责版本安装、启动和插件管理，不修改 DSH 网页界面。社区开源项目，非 DeepSeek 官方产品。
type: plugins
categories:
- ui
plugin_tags: &id001
- 启动器
- 多实例
- 版本管理
weight: 1010
params:
  plugin:
    id: dsh-x
    name: DSH-X
    category: ui
    status: community
    repo: https://github.com/yyh-001/DSH-X
    install: 从 GitHub Releases 下载对应平台安装包（Windows / macOS / Linux；无桌面环境可 npx dsh-x-core）
    summary: DSH 的第三方桌面启动器：启动项与多实例，版本、插件、整合包、MCP 和技能管理；只负责版本安装、启动和插件管理，不修改 DSH 网页界面。社区开源项目，非 DeepSeek 官方产品。
    features:
    - 启动项与多实例：按项选择用户目录、profile、版本和端口，支持并行启动、运行中追加
    - 版本管理：独立管理已安装版本，支持检测新版本、手动安装、卸载与为启动项指定版本
    - 插件与整合包：按环境安装 / 开关 / 更新插件，配置官方自定义插件市场默认索引；整合包市场支持瀑布流浏览、搜索、排序与导入导出
    - MCP 与技能：配置 MCP 服务器，导入、管理与开关技能
    - 跨平台：Windows / macOS / Linux 安装包，支持托盘 / 菜单栏常驻与开机自启，自带 npm / pnpm 包装
    tags: *id001
    flag: 社区项目，非官方
    notes: DSH-X 启动的是 DSH 官方原版 Web 页面，只做版本安装 / 启动 / 插件管理，不修改 DSH 网页界面；与 DSH Desktop（anywhere-labs / dataelement / Tauri 版）是不同项目，注意区分。安装包从 Releases 下载，非 dsh plugin add 路径。
    repo_confirmed: true
    install_kind: manual
    gh:
      stars: 789
      forks: 26
      issues: 5
      language: JavaScript
      license: MIT
      pushed_at: '2026-11-26T10:38:40Z'
      archived: false
      slug: yyh-001/DSH-X
      stars_label: '789'
      forks_label: '26'
      pushed_date: '2026-11-26'
      stale: false
    entry_updated: '2026-11-30'
    category_label: 界面与体验
    status_label: 社区
    weight: 1010
    url: /dsh/plugins/dsh-x/
  generated: true
lastmod: '2026-11-30'
---

DSH 的第三方桌面启动器：启动项与多实例，版本、插件、整合包、MCP 和技能管理；只负责版本安装、启动和插件管理，不修改 DSH 网页界面。社区开源项目，非 DeepSeek 官方产品。
