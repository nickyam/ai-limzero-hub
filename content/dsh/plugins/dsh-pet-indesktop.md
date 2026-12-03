---
title: dsh-pet-indesktop（大肥鱼桌宠）
description: 在 DSH 网页界面右下角放一只手绘「大肥鱼」桌宠：蓝头发、鳍状耳朵、鲸鱼尾巴，会呼吸浮动、可拖动、点一下说一句中英双语，八种配色皮肤随时切换。
type: plugins
categories:
- fun
plugin_tags: &id001
- 桌宠
- 大肥鱼
- 皮肤
- 彩蛋
weight: 1010
params:
  plugin:
    id: dsh-pet-indesktop
    name: dsh-pet-indesktop（大肥鱼桌宠）
    aliases:
    - 大肥鱼
    - Big Fat Fish
    - dsh-pet-indesktop
    category: fun
    status: community
    repo: https://github.com/Gjs9178U/dsh-pet-indesktop
    install: dsh plugin --profile web add github:Gjs9178U/dsh-pet-indesktop
    summary: 在 DSH 网页界面右下角放一只手绘「大肥鱼」桌宠：蓝头发、鳍状耳朵、鲸鱼尾巴，会呼吸浮动、可拖动、点一下说一句中英双语，八种配色皮肤随时切换。
    features:
    - 八种配色皮肤：深海蓝 / 樱花粉 / 薄荷绿 / 暮光紫 / 焦糖金 / 雪白银 / 墨黑 / 余烬红，在侧边栏按钮弹出的面板里点色块切换并记住选择
    - 交互：上下浮动、左右摇摆、缓慢呼吸；鼠标与触摸都能拖动，松开记住位置；点一下说一句中英双语台词后自行消失
    - 自包含资源：八张 PNG 随插件分发，由宿主半边 /dsh-pet-indesktop/assets/skins/<id>.png 提供，动效是外层 CSS，没有任何第三方请求
    - 开关与状态：侧边栏底部「桌宠 开 / 关」随时隐藏或叫回；状态存 $DSH_HOME/pet-indesktop/state.json，可查 /status.json 存活探针
    tags: *id001
    flag: 与已收录的 dsh-pet（PC2005-cloud/dsh-pet，100+ 段透明动画、可多开可独立运行）不是同一项目；也不同于 MerZlin/dsh-pet-indesktop 那个基于 PySide6 的独立桌面宠物。本条按文章特征（网页右下角、蓝头发鲸鱼尾、八色皮肤）锁定 Gjs9178U 这份
    notes: 官方仓库 github.com/Gjs9178U/dsh-pet-indesktop，package.json 名 dsh-pet-indesktop 0.5.0（BSD-3-Clause），与文章写的 0.5.0 一致。安装后必须重启 DSH 服务并 Ctrl+Shift+R 强刷，否则看到的界面仍没有桌宠——README 把这两步列为「必须」。画面带画师 OleapCrow 标记，由仓库所有者提供、非本项目原创也非 DeepSeek 官方素材，授权见仓库 LICENSE。README 自述未在真实 DSH 宿主上实装验证，按收录规则不要求本机实装，这条前提留在 notes 供判断。
    repo_confirmed: true
    install_kind: git
    gh:
      stars: 7
      forks: 0
      issues: 2
      language: JavaScript
      license: NOASSERTION
      pushed_at: '2026-10-20T05:43:17Z'
      archived: false
      slug: Gjs9178U/dsh-pet-indesktop
      stars_label: '7'
      forks_label: '0'
      pushed_date: '2026-10-20'
      stale: false
    entry_updated: '2026-11-29'
    category_label: 娱乐与彩蛋
    status_label: 社区
    weight: 1010
    url: /dsh/plugins/dsh-pet-indesktop/
  generated: true
lastmod: '2026-11-29'
---

在 DSH 网页界面右下角放一只手绘「大肥鱼」桌宠：蓝头发、鳍状耳朵、鲸鱼尾巴，会呼吸浮动、可拖动、点一下说一句中英双语，八种配色皮肤随时切换。
