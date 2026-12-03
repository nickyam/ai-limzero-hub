---
title: open-design
description: 首个协作式 AI 设计智能体工作区，本地优先、开源：用简要需求驱动 Agent 生成遵循设计系统的原型、演示稿、图表与视频。
type: plugins
categories:
- visual
plugin_tags: &id001
- 设计
- 多模态
- 演示文稿
weight: 1030
params:
  plugin:
    id: open-design
    name: open-design
    category: visual
    status: community
    repo: https://github.com/nexu-io/open-design
    install: od agent setup deepseek-harness
    summary: 首个协作式 AI 设计智能体工作区，本地优先、开源：用简要需求驱动 Agent 生成遵循设计系统的原型、演示稿、图表与视频。
    features:
    - 协作式 AI 设计工作区：团队与 Agent 共创，分享作品、交换反馈、迭代
    - agent 原生、模型无关：直接复用 PATH 中已有的 claude / codex / cursor 等作为设计引擎
    - 本地优先 + BYOK（自带密钥），代理含 SSRF 防护
    - 四平面可组合：插件 / 功能技能 / 设计模板 / 设计系统均为可版本化目录
    - 品牌级默认渲染：每次生成读取 DESIGN.md 作为品牌契约，附 151 个设计系统包
    tags: *id001
    notes: 接入 DSH 原生运行时：先装官方 dsh CLI，再运行 `od agent setup deepseek-harness` 安装 / 修复 OD 连接组件；也可用 `od mcp install deepseek-harness` 一键装 MCP。macOS 桌面版因系统 od 命令冲突，建议从 App 内 Settings → MCP server 复制路径。
    repo_confirmed: true
    install_kind: manual
    gh:
      stars: 109668
      forks: 12378
      issues: 1463
      language: TypeScript
      license: Apache-2.0
      pushed_at: '2026-11-26T18:05:14Z'
      archived: false
      slug: nexu-io/open-design
      stars_label: 109.7k
      forks_label: 12.4k
      pushed_date: '2026-11-26'
      stale: false
    entry_updated: '2026-11-06'
    category_label: 视觉与设计
    status_label: 社区
    weight: 1030
    url: /dsh/plugins/open-design/
  generated: true
lastmod: '2026-11-06'
---

首个协作式 AI 设计智能体工作区，本地优先、开源：用简要需求驱动 Agent 生成遵循设计系统的原型、演示稿、图表与视频。
