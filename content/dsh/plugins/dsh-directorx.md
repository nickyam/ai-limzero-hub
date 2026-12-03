---
title: DirectorX（视频 Agent）
description: 第一个以 DSH 为内核的 Video Agent：从导演决策、剧本分镜，到图像 / 视频 / 音频生成、ffmpeg 剪辑质检与交付，在同一条可审计的生产链上完成。
type: plugins
categories:
- content
plugin_tags: &id001
- 视频
- 分镜画布
- Agent
- ffmpeg
weight: 1010
params:
  plugin:
    id: dsh-directorx
    name: DirectorX（视频 Agent）
    aliases:
    - DirectorX
    - dsh-directorx
    - 视频 Agent
    category: content
    status: community
    repo: https://github.com/LaplaceYoung/dsh-directorx
    install: dsh plugin --profile web add .
    dsh_host: '>=0.1.1-rc.2'
    summary: 第一个以 DSH 为内核的 Video Agent：从导演决策、剧本分镜，到图像 / 视频 / 音频生成、ffmpeg 剪辑质检与交付，在同一条可审计的生产链上完成。
    features:
    - 无限分镜画布：节点是镜头、连线是承接，DSH 浮窗绑定当前画布工作区，生成条只投递意图
    - 四个能力各自开关：Vision / Image / Video / Audio，按阶段产物走 brief → … → deliver 的 directorx_stage
    - 知识与技能检索：directorx_knowledge_search / read 与 directorx_skill_search / read 读全文，不把配方塞进提示词
    - 确定性 ffmpeg 质检：镜头拆解、粗剪、批处理与交付都在工具箱里，分镜画布可重渲染
    - 设置挂在命名空间 directorx，浏览器半侧读 settingsScope 镜像；复杂分叉走 DSH 标准提问而不是正文编号菜单
    tags: *id001
    flag: README 要求 DSH 0.1.1-rc.2+ 的 Web 配置（npm i -g @deepseek-ai/dsh@next，当时未打 @latest）与 Node.js 22.19+；npm registry 上查不到 dsh-directorx 包，只能从仓库本地目录装，别按 npm 包去 add
    notes: 官方仓库 github.com/LaplaceYoung/dsh-directorx，package.json 名 dsh-directorx 0.2.0（Apache-2.0，engines.node >=22.19）。README「快速开始」给的命令是在插件目录里执行 dsh plugin --profile web add .，本条按 README 原样写；没有可复制的 npm 包名，所以安装前得先拿到仓库代码。写条目时 README 已经要求 Node 22.19+，比文章发布时更新的宿主版本口径以 README 为准。
    repo_confirmed: true
    install_kind: local
    dsh_host_label: ≥0.1.1-rc.2
    gh:
      stars: 52
      forks: 15
      issues: 4
      language: JavaScript
      license: Apache-2.0
      pushed_at: '2026-10-09T21:49:15Z'
      archived: false
      slug: LaplaceYoung/dsh-directorx
      stars_label: '52'
      forks_label: '15'
      pushed_date: '2026-10-09'
      stale: false
    entry_updated: '2026-11-29'
    category_label: 内容创作与办公
    status_label: 社区
    weight: 1010
    url: /dsh/plugins/dsh-directorx/
  generated: true
lastmod: '2026-11-29'
---

第一个以 DSH 为内核的 Video Agent：从导演决策、剧本分镜，到图像 / 视频 / 音频生成、ffmpeg 剪辑质检与交付，在同一条可审计的生产链上完成。
