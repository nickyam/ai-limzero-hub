---
title: oh-story-dsh
description: oh-story-dsh 是 DeepSeek Harness（DSH）的社区插件，把小说、短剧、互动游戏与视频解说四大创作工作台打包集成进 DSH Web，为本地作品目录提供专业的故事创作、改编与生产工具（与 DeepSeek 无隶属关系）。
type: plugins
categories:
- content
plugin_tags: &id001
- 小说
- 短剧
- 游戏脚本
- 视频解说
- 工作流
weight: 1020
params:
  plugin:
    id: oh-story-dsh
    name: oh-story-dsh
    category: content
    status: community
    repo: https://github.com/zenstory-ai/oh-story-dsh
    install: 'npx -y --package pnpm@11.7.0 --package @deepseek-ai/dsh@0.2.1-rc.5 dsh plugin --profile web add @oh-story/dsh@0.1.23 &&

      npx -y @deepseek-ai/dsh@0.2.1-rc.5 web

      '
    summary: oh-story-dsh 是 DeepSeek Harness（DSH）的社区插件，把小说、短剧、互动游戏与视频解说四大创作工作台打包集成进 DSH Web，为本地作品目录提供专业的故事创作、改编与生产工具（与 DeepSeek 无隶属关系）。
    features:
    - 四大创作工作台：DSH Web 新增小说、短剧、游戏、视频解说工作台，各配固定版本上游 Skills
    - 文件即创作事实：工作台只投影项目文件、不写并行库，人工未保存内容不被并发 Agent 覆盖
    - 媒体生产先确认：生图 / 生视频 / 配音 / 生音乐先在 Chat 展示预检，用户确认后才调用供应商 API
    - 不占其他场景：仅当 workspace 真有创作项目时接管布局，可收起并记住选择
    - 纯 DSH 原生扩展：Agent / 会话 / 模型 / 权限审批 / Chat 仍是 DSH 原生，插件只加 Skills、Roles 与工作流
    tags: *id001
    notes: README 示例安装固定 @oh-story/dsh@0.1.23 与 dsh@0.2.1-rc.5；社区插件，与 DeepSeek 无隶属关系。
    repo_confirmed: true
    install_kind: manual
    gh:
      stars: 837
      forks: 119
      issues: 27
      language: JavaScript
      license: MIT
      pushed_at: '2026-11-24T18:16:30Z'
      archived: false
      slug: zenstory-ai/oh-story-dsh
      stars_label: '837'
      forks_label: '119'
      pushed_date: '2026-11-24'
      stale: false
    entry_updated: '2026-11-06'
    category_label: 内容创作与办公
    status_label: 社区
    weight: 1020
    url: /dsh/plugins/oh-story-dsh/
  generated: true
lastmod: '2026-11-06'
---

oh-story-dsh 是 DeepSeek Harness（DSH）的社区插件，把小说、短剧、互动游戏与视频解说四大创作工作台打包集成进 DSH Web，为本地作品目录提供专业的故事创作、改编与生产工具（与 DeepSeek 无隶属关系）。
