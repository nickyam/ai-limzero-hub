---
title: dsh-drawai（右栏可编辑画布）
description: 在 DSH 右侧栏放一块可编辑画布，画布文件 .drawai 存在当前工作区里，人在界面拖的框和模型在对话里改的是同一份文件——图和视频都以源文件交接，改完还能接着改、渲完回填到画布上。
type: plugins
categories:
- visual
plugin_tags: &id001
- 画布
- 画图
- 视频
- SVG
- 设计
weight: 1010
params:
  plugin:
    id: dsh-drawai
    name: dsh-drawai（右栏可编辑画布）
    aliases:
    - drawai
    - DrawAI 画布
    - 可编辑画布
    category: visual
    status: community
    repo: https://github.com/fourzkw/dsh-drawai
    install: dsh plugin --profile web add dsh-drawai
    dsh_host_note: 宿主按 peer @deepseek-ai/dsh-tools 给三段范围（0.1.0-rc.1 线 / 0.1.5-rc.1 线 / 0.2.0-rc.1 线），非单一连续区间
    summary: 在 DSH 右侧栏放一块可编辑画布，画布文件 .drawai 存在当前工作区里，人在界面拖的框和模型在对话里改的是同一份文件——图和视频都以源文件交接，改完还能接着改、渲完回填到画布上。
    features:
    - 画布支持形状、独立文字、表格、SVG、位图节点与直线/折线/曲线/自环/悬空连线，多选、图层、顺序、对齐、翻页齐全，双击编辑文字与表格
    - 模型用 diagram_read 读结构/样式/选区与文件版本，diagram_apply 接 15 个结构化操作增删改节点和边、原子写回；expectRevision 版本不符就拒绝写入，防两个会话并发时静默覆盖
    - diagram_export 在宿主侧直接导 SVG/PNG，不开画布侧栏也能用，QQ、CLI 这类无右栏通道同样能拿到成品图
    - 旧 .drawio 打开时迁移成同目录 .drawai 并保留原文件，迁移后被外部改过会提示冲突；多页画布顶部有页签，可切页与按页重命名
    - 视频节点配 shotcraft_search 镜头卡，连线顺序决定镜头顺序；motion_project 建工程整理分镜并编辑 scene-*.tsx，motion_preview 出定调帧，motion_render 后台渲染后 apply 回填到视频节点
    - 图片/视频绘制复刻：图片转可编辑 SVG，视频抽帧绘制后导出；Freesound 音效带许可信息，motion_voice 处理旁白；官方提供 15 种整片视觉风格与在线风格展示页
    tags: *id001
    flag: 文生图当前未开放，已有文生图节点仍可显示与编辑；图片/视频复刻结果取决于原图、颜色数、细节参数与字符预算，不保证与原素材完全一致，逐像素还原找错工具。首次用视频功能要联网初始化约 260MB 视频运行时 + 110MB FFmpeg，落在 ~/.dsh 下、重装插件不用重下；下载器不自动读 HTTP_PROXY/HTTPS_PROXY，可配 DRAWAI_FFMPEG_MIRROR 指向可直连镜像或装好 FFmpeg 后设 DRAWAI_FFMPEG_PATH。桌面版与 Web 分开装、装完必须完全重启对应宿主才在右侧栏出现「DrawAI 画布」；.drawio.svg/.png/.html 这类内嵌载体不支持，外链或相对路径图片不直接显示。
    notes: 官方仓库 github.com/fourzkw/dsh-drawai（MIT，master，fork=False，npm latest 0.4.10、engines node>=20；peer @deepseek-ai/dsh-tools 为三段范围，版本以官方现值为准）。README 安装示例写 dsh-drawai@0.4.6，按纪律不写死版本，安装栏用不带版本号的包名；也支持 add github:fourzkw/dsh-drawai 从仓库装当前版本。文章讲 0.4.9，其三个更新点——motion_setup（status/prepare）把环境准备从工具调用里挪出、signal 一路传到渲染/裁切/拼图/ffmpeg 使取消真的能取消、运行时安装改用可复用 staging 目录抗摔——与官方 docs/release.md 的 0.4.9 发布说明一致。diagram_read/apply/export、expectRevision、.drawio 迁移、15 种风格、文生图暂停、复刻不保证一致等要点均与官方 README 吻合，按 README 写进条目。文章「500 多兆」属作者口径，官方 release 写 260MB 运行时 + 110MB FFmpeg；科幻 HUD / GROW DAY 样片、作者对排版能力的评价与阅读统计不采信。
    repo_confirmed: true
    install_kind: plain
    gh:
      stars: 957
      forks: 43
      issues: 5
      language: JavaScript
      license: NOASSERTION
      pushed_at: '2026-12-01T16:58:37Z'
      archived: false
      slug: fourzkw/dsh-drawai
      stars_label: '957'
      forks_label: '43'
      pushed_date: '2026-12-01'
      stale: false
    entry_updated: '2026-12-02'
    category_label: 视觉与设计
    status_label: 社区
    weight: 1010
    url: /dsh/plugins/dsh-drawai/
  generated: true
lastmod: '2026-12-02'
---

在 DSH 右侧栏放一块可编辑画布，画布文件 .drawai 存在当前工作区里，人在界面拖的框和模型在对话里改的是同一份文件——图和视频都以源文件交接，改完还能接着改、渲完回填到画布上。
