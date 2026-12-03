---
title: dsh-see-now（实时看屏）
description: 把屏幕、摄像头或视频文件变成一串按画面变化筛选过的帧，拼成一张图交给模型看——静止画面几乎不出图，只传「变了」的那几帧，适合陪看操作过程与跟踪画面变化。
type: plugins
categories:
- visual
plugin_tags: &id001
- 看屏
- 视觉
- 变化帧
- 陪看
weight: 1010
params:
  plugin:
    id: dsh-see-now
    name: dsh-see-now（实时看屏）
    aliases:
    - see-now
    - 看屏幕
    - 实时视觉
    category: visual
    status: community
    repo: https://github.com/SAOS-3624/dsh-see-now
    install: dsh plugin --profile web add dsh-see-now
    dsh_host: '>=0.1.0-rc.7'
    summary: 把屏幕、摄像头或视频文件变成一串按画面变化筛选过的帧，拼成一张图交给模型看——静止画面几乎不出图，只传「变了」的那几帧，适合陪看操作过程与跟踪画面变化。
    features:
    - 每帧先打 0–255 变化分，只留硬切或攒够运动量的帧，几帧拼进同一张图共用一次编码成本
    - 四档画质 low/standard/high/ultra，按屏幕物理像素裁区域（说一句「框这块」拖框即可），节奏可分 calm/normal/dense
    - 会话内 /seenow 开看、/seenow off 停、/seenow status 查状态、show/hide 显隐悬浮窗；命令不提交用户消息、不额外开一轮
    - 除屏幕外可看摄像头与回放视频文件，音轨走 OpenAI 兼容转写，台词带时间码可与画面帧对齐
    - 悬浮窗样式可选实时玻璃/静态磨砂/纯色/自动，与配音共用 ~/.dsh/watch-window.json；配置写 ~/.dsh/see-now.json，改完重开宿主生效
    tags: *id001
    flag: Windows/macOS 抓屏依赖 ffmpeg 且要在系统隐私设置里给跑 DSH 的 App 勾屏幕录制权限，Wayland 走 portal 链不用 ffmpeg；抓的是屏幕上正在显示的像素，窗口被遮挡或最小化会发黑；长会话里宿主的图片省略机制会永久改写会话历史、导致前缀缓存重算，建议陪看一两小时后开新会话、别一直挂 dense；派子代理看图约需 2.2 万 token，主模型自己看一张宫格约 222 token，看一眼屏幕别走子代理。
    notes: 官方仓库 github.com/SAOS-3624/dsh-see-now（Apache-2.0，main，package.json 0.2.9、engines node>=20、peer @deepseek-ai/dsh-tools>=0.1.0-rc.7，版本以官方仓库现值为准）。安装用 dsh plugin --profile web add dsh-see-now，桌面端换 --profile desktop（该 profile 需先开过一次桌面端才初始化），装完须重启宿主；旧会话下一轮即可见到 see_now 工具，挂不上多半是没重启或装了旧副本。卸载 remove、升级 update 同 profile。/seenow 命令在 headless 或老版本宿主无 commands 服务时自动跳过注册、工具照常用。宿主适配按 peer dsh-tools 下限，README 未给逐版本承诺。
    repo_confirmed: true
    install_kind: plain
    dsh_host_label: ≥0.1.0-rc.7
    gh:
      stars: 799
      forks: 83
      issues: 1
      language: JavaScript
      license: Apache-2.0
      pushed_at: '2026-11-29T11:33:29Z'
      archived: false
      slug: SAOS-3624/dsh-see-now
      stars_label: '799'
      forks_label: '83'
      pushed_date: '2026-11-29'
      stale: false
    entry_updated: '2026-11-30'
    category_label: 视觉与设计
    status_label: 社区
    weight: 1010
    url: /dsh/plugins/dsh-see-now/
  generated: true
lastmod: '2026-11-30'
---

把屏幕、摄像头或视频文件变成一串按画面变化筛选过的帧，拼成一张图交给模型看——静止画面几乎不出图，只传「变了」的那几帧，适合陪看操作过程与跟踪画面变化。
