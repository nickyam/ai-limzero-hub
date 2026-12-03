---
title: dsh-skin-maid-atelier（深海女仆工坊皮肤）
description: DSH Web UI 的鲸鱼娘主题皮肤之一：两位鲸鱼娘女仆配深海蓝蕾丝与 Q 版侧栏，把界面布置成女仆工坊；纯展示层插件，不注入服务、不改模型请求，亮暗主题自动切换。
type: plugins
categories:
- fun
plugin_tags: &id001
- 皮肤
- 主题
- 界面增强
weight: 1010
params:
  plugin:
    id: dsh-skin-maid-atelier
    name: dsh-skin-maid-atelier（深海女仆工坊皮肤）
    aliases:
    - maid-atelier
    - '@smalltailqwq/dsh-client-ui-skin-maid-atelier'
    - 鲸鱼娘皮肤
    category: fun
    status: community
    repo: https://github.com/Small-tailqwq/dsh-deep-whale/tree/main/maid-atelier
    install: dsh plugin --profile web add '@smalltailqwq/dsh-client-ui-skin-maid-atelier'
    summary: DSH Web UI 的鲸鱼娘主题皮肤之一：两位鲸鱼娘女仆配深海蓝蕾丝与 Q 版侧栏，把界面布置成女仆工坊；纯展示层插件，不注入服务、不改模型请求，亮暗主题自动切换。
    features:
    - 双女仆工坊场景：立绘整层挂在对话区内部，随聊天区尺寸自适应，聊天记录与输入器之下
    - 深海蓝/陶瓷白/长春花蓝/柔金配色可在「设置 → 皮肤管理」热切换；亮色消息气泡可调背景亮度 60%~100%（默认 80%）与简洁过程行
    - Q 版侧栏角色、视口装饰与 favicon 三表情随机；安装为 Web App 固定托腮图
    - 加载失败时默认用双女仆立绘装饰原生错误报告，窄屏重排
    - 素材随包同源路由分发，激活不依赖任何远程 URL
    tags: *id001
    flag: 美术资源 CC BY-NC-SA 4.0 禁止商业使用；与 dsh-web-all 自带皮肤中心的适配版不能叠装
    notes: 官方仓库 Small-tailqwq/dsh-deep-whale 的 maid-atelier 子目录，npm 包 @smalltailqwq/dsh-client-ui-skin-maid-atelier（另两套皮肤 orca-link 与管理器 skin-manager 分开建条目）。README 明确：已装 @linxin666/dsh-web-all 的用户请在 dsh-web 自带皮肤中心装适配版，standalone 版与皮肤中心版样式契约不同，不能同 profile 叠装。同时装多套皮肤必须装并保持 skin-manager 启用，否则界面错乱；首次装完重启一次 DSH 再切。素材署名链为一创上善（鲸鱼娘原作）、二创 ZipZipPipe（DeepSeek 元素女仆鲸鱼娘）、三创作者本人，代码 MIT、美术禁商用。文中「3.1k 星」属文章口径，本站以 GitHub API 为准。
    repo_confirmed: true
    install_kind: named
    gh:
      stars: 3152
      forks: 103
      issues: 6
      language: TypeScript
      license: NOASSERTION
      pushed_at: '2026-11-26T08:29:37Z'
      archived: false
      slug: Small-tailqwq/dsh-deep-whale
      stars_label: '3152'
      forks_label: '103'
      pushed_date: '2026-11-26'
      stale: false
    entry_updated: '2026-11-27'
    category_label: 娱乐与彩蛋
    status_label: 社区
    weight: 1010
    url: /dsh/plugins/dsh-skin-maid-atelier/
  generated: true
lastmod: '2026-11-27'
---

DSH Web UI 的鲸鱼娘主题皮肤之一：两位鲸鱼娘女仆配深海蓝蕾丝与 Q 版侧栏，把界面布置成女仆工坊；纯展示层插件，不注入服务、不改模型请求，亮暗主题自动切换。
