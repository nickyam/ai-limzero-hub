---
title: dsh-okf
description: 把科研 PDF / docx 等文档编进本地 OKF Markdown 知识库，在会话里做检索、证据链、覆盖度分析与综述写作；以 Claim 为引用原子，Agent 走编好的类型图而不是整篇读 PDF。
type: plugins
categories:
- memory
plugin_tags: &id001
- 知识库
- 论文精读
- 证据链
- 综述
weight: 1010
params:
  plugin:
    id: dsh-okf
    name: dsh-okf
    aliases:
    - OKF 知识库
    - 科研 PDF 精读
    category: memory
    status: community
    repo: https://github.com/1-CellBio/dsh-okf
    install: dsh plugin --profile web add github:1-CellBio/dsh-okf
    summary: 把科研 PDF / docx 等文档编进本地 OKF Markdown 知识库，在会话里做检索、证据链、覆盖度分析与综述写作；以 Claim 为引用原子，Agent 走编好的类型图而不是整篇读 PDF。
    features:
    - 文档收录：okf_ingest 接受文件或目录递归；PDF 走文本层 + pdfjs 兜底，扫描件栅格化交多模态模型；docx / pptx / xlsx / epub 直接转 Markdown
    - 全文分段编译：按约 12k 字符切段 map-reduce，后半部分不会被丢掉；Gene / Pathway 默认不抽，需显式打开
    - 可引用的 Markdown 文库：论文、主题、方法、实体、数据集、基因、通路、论断、笔记、问题、综述交叉链接，存在工作区 OKF/ 下
    - 检索与图谱：okf_search（IDF/标题加权，可选向量融合）、okf_evidence、okf_compare、okf_backlinks、okf_neighbors、okf_graph 多跳邻居
    - 覆盖度与校对：主题 × 年份热力图、方法 / 数据集 / 基因 / 通路缺口；近义枢纽双栏对照与 AI 合并建议
    - 综述与导出：起草 → okf_cite_check 校验引用 id → okf_save_survey；okf_bib / okf_export / okf_pack / okf_merge 输出 BibTeX、Pandoc markdown、LaTeX
    tags: *id001
    flag: 不是装完即用：README 要求先 git clone 本地 checkout、pnpm install 构建 lib/，再 dsh plugin add ./dsh-okf；模型与 API key 全部由 Harness 管，插件自己不配模型
    notes: 官方仓库 github.com/1-CellBio/dsh-okf，npm 包 dsh-okf latest 0.1.0（MIT，Node >=20），package.json 带 postinstall（link-host-packages）。README 给的三条安装路径是本地目录 add ./dsh-okf、按 commit 固定 add github:1-CellBio/dsh-okf#<commit>、以及先 pnpm install 构建；本条安装命令取「按仓库装」的写法，不带 commit 是因为没有固定版本需求。文章作者把本插件当作 dsh-session-library 的「备选款」用来长文精读，并说 postinstall 报错、跳过构建脚本后装成功——这是作者实机口径；按官方 README，Huakira/dsh-session-library 实为会话管理插件、与长文精读无关，故本站只收本条、不收 session-library。
    repo_confirmed: true
    install_kind: git
    gh:
      stars: 6
      forks: 2
      issues: 1
      language: TypeScript
      pushed_at: '2026-08-21T13:55:27Z'
      archived: false
      slug: 1-CellBio/dsh-okf
      stars_label: '6'
      forks_label: '2'
      pushed_date: '2026-08-21'
      stale: false
    entry_updated: '2026-11-29'
    category_label: 记忆与知识
    status_label: 社区
    weight: 1010
    url: /dsh/plugins/dsh-okf/
  generated: true
lastmod: '2026-11-29'
---

把科研 PDF / docx 等文档编进本地 OKF Markdown 知识库，在会话里做检索、证据链、覆盖度分析与综述写作；以 Claim 为引用原子，Agent 走编好的类型图而不是整篇读 PDF。
