---
title: Perch AI：每月白送 20 刀用量，但它不是一把 API Key
date: '2026-12-03'
lastmod: '2026-12-03'
summary: Starter 免费档每月 20,000 PT（1000 PT = 1 美元）、免绑卡，DeepSeek V4.1 Flash 和 GLM 5.3 Flash 在名单里；边界是套餐不含直接 API、数据计划默认开、额度不结转。
related_cat: AI推理工具
related_slug: perch-ai
tags:
- 免费额度
- 大模型
- 使用方法
---

在 X 上看到 Perch AI 的免费档，去官网把定价页和 FAQ 对了一遍。每月 20 美元用量、不要卡，这两条是真的；但「能不能当 API 用」这件事，得先把官方的原话看清楚。

## 20 刀是什么

Starter 标着 $0，FAQ 直接写「No card needed」，没有候补名单，Google 或 GitHub 登录就生效。每月给 20,000 PT，官网注明 1,000 PT = 1 美元，也就是 20 刀的模型用量。

这里最容易被误读的是 PT 的单位。它是按美元计价的额度，不是 token 数——花多用少看 Usage 页，别拿 token 去除。当前免费名单是 Laguna S 2.1、DeepSeek V4.1 Flash（1M 上下文，适合代码和长文）、GLM 5.3 Flash（原生工具调用，适合多步 Agent）；Qwen 3.8 Max 的限免已经在 11 月 20 日结束。额度按月刷新，不结转。

![Perch 定价页的 Starter 档，$0、不用卡、每月含 $20 用量，2026-12-14 截图](/images/blog/perch-starter.jpeg)

三端共用一个账号：网页、桌面、CLI。终端党装完 `perchai-cli`，`perch login` 就能用，`/usage` 看额度、`/model` 换模型。

## 它不给 API

想把这 20 刀变成一把 Key，是行不通的。官网定价页和 FAQ 都写明：套餐不含直接 API，Perch 的内部接口不是公开 API，直调可能被拦截限流，反复尝试可能导致账号被封停。Pro 和 Ultra 也一样不含。

GitHub 上有个 perch2api，把内部接口包成 OpenAI 兼容网关，本地起服务按 `/v1/chat/completions` 格式调。README 自己写着「非官方、与 Perch 无关联」，本质是靠你的登录账号驱动官方内部接口——正是官方警告的那件事。能跑，但别拿主力账号当生产通道。

需要 OpenAI 兼容的接口，可以用 BYOK 接自己的 Key，走自己的供应商额度，Perch 不限额，也不动那 20 刀。

## 两个默认设置

**数据计划默认开。** Perch 出资的 Starter 用量，经脱敏和转换后可能用于 AI 训练与评估。官网写的是「Eligible Perch-funded Starter usage may contribute to Derived Training Data」，原始内容和可关联内容不对外授权。介意的话去 Settings → Privacy 关掉 Starter Data Program。

**账号风险自己扛。** 上面那个第三方网关，官方的态度已经说得很明白，要用就拿小号试。

官网：[perchai.app/pricing](https://www.perchai.app/pricing)
