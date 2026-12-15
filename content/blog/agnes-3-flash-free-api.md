---
title: Agnes 3.0 Flash：现在不要钱的 512K 模型，挂进 WorkBuddy 不烧积分
date: '2026-12-15'
lastmod: '2026-12-15'
summary: 国内站 Agnes 3.0 Flash 的输入、输出、缓存三项当前都是 ¥0（官方叫「天使用户体验价」），512K 上下文、最大输出 65,536，OpenAI 兼容还带 Anthropic 兼容的 /v1/messages。加进 WorkBuddy 的自定义模型，写东西查资料走的是自己的 Key，不扣平台积分。免费能持续多久，官方两处说法对不上。
related_cat: 大模型API
related_slug: agnes-ai
tags:
- 免费额度
- 大模型
- 使用方法
---

大部分「免费模型」只有两种形态：网页上能玩、API 要钱；或者送一笔试用金，用完就完。Agnes 这个属于第三种——API 直接标价 ¥0，而且标在正式的定价表里，不是活动弹窗。

先把这句话拆开看：定价表里有「刊例价」和「天使用户体验价」两列。前者是优惠结束后的标准价，后者是现在实际扣的钱。

## 现在的价格

| 计费项 | 刊例价 | 天使用户体验价 |
|---|---|---|
| 输入缓存命中 | ¥0.035 / 百万 | ¥0 |
| 输入 Token | ¥0.35 / 百万 | ¥0 |
| 输出 Token | ¥1.00 / 百万 | ¥0 |

三项全是 0，也就是调这个模型当前不产生费用。

![Agnes 定价页里 agnes-3.0-flash 的计费项，2026-12-15 截图](/images/blog/agnes-pricing-zero.jpeg)

不是白送的无限量，有两道闸：

**一是 RPM。** 免费用户的每分钟请求数由平台动态调整，官方文档写的是「以控制台当前展示的限额为准」，没有给固定数字。免费 Key 和 Token Plan Key 走不同的限制池，多建几个 Key 不会叠加额度。

**二是「天使用户」这个身份。** 体验价只对默认用户（`default`）生效。一旦订阅了 Agent Plan，就改成按刊例价折算 Credits，不再享受这次的限时免费。也就是说：想要免费，就别订阅。

## 模型本身

| 项 | 值 |
|---|---|
| 模型名 | `agnes-3.0-flash` |
| 上下文 | 512K |
| 最大输出 | 65,536 Token |
| 输入 | 文本、图像 URL、视频画面 |
| 输出 | 文本 |
| 兼容 | OpenAI、Anthropic（`/v1/messages`） |

![Agnes 文档里 Agnes 3.0 Flash 的接入参数表，2026-12-15 截图](/images/blog/agnes-docs-params.jpeg)

512K 上下文配 64K 输出，这个组合在免费档里不常见。官方的定位是给 Agent 和代码任务用，主打的也是工具调用、多步编排、长任务里不跑偏。

视频理解是它比较特别的一项：把 MP4 转成 Base64 塞进 `video_url` 内容块，模型能描述画面变化。官方文档举的例子是识别黄 → 蓝 → 红三帧的切换。日常用不上，但如果你想做个「看视频写摘要」的小工具，这算一个现成的入口。

## 怎么接

Base URL 是 `https://api.agnes-ai.cn/v1`，OpenAI SDK 改两行：

```python
import os
from openai import OpenAI

client = OpenAI(
    base_url="https://api.agnes-ai.cn/v1",
    api_key=os.environ["AGNES_API_KEY"],
)

resp = client.chat.completions.create(
    model="agnes-3.0-flash",
    messages=[{"role": "user", "content": "把这段需求拆成可执行的步骤。"}],
    max_tokens=2048,
)
print(resp.choices[0].message.content)
```

想要它想清楚再答，加一个扩展字段：

```python
extra_body={"chat_template_kwargs": {"enable_thinking": True}}
```

三条端点各管一件事：`/v1/chat/completions` 是 OpenAI 常规写法，`/v1/responses` 是 OpenAI 的新响应接口（用 `input` 传参、从 `output` 取文本），`/v1/messages` 是 Anthropic 兼容——请求头用 `x-api-key` 加 `anthropic-version`，不是 Bearer。

理论上 Claude Code 这类吃 Anthropic 接口的工具也能接，但官方文档没给 Claude Code 的配置示例，要自己试，我没验。

## 挂进 WorkBuddy

WorkBuddy 支持自定义模型，加进去之后聊天就用你自己的 Key，走 Agnes 的免费额度，不动 WorkBuddy 的积分。

左下角头像 → 设置 → 模型 → 自定义模型 → 添加模型，供应商选「自定义」，三项填完点测试：

| 字段 | 填什么 |
|---|---|
| 接口地址 | `https://api.agnes-ai.cn/v1` |
| API Key | 在 Agnes「API 平台 → API 密钥」里新建 |
| 模型名称 | `agnes-3.0-flash` |

![WorkBuddy 添加自定义模型：填 Base URL、API Key、模型名，连接成功](/images/blog/agnes-workbuddy-add.jpeg)

保存后它会出现在自定义模型列表里，和别的自定义模型并列：

![WorkBuddy 的自定义模型列表，agnes-3.0-flash 已在列](/images/blog/agnes-workbuddy-list.jpeg)

两个细节值得先知道：

- **接口地址要带 `/v1`。** WorkBuddy 的这个框填的是完整 base URL，不是根域名。
- **模型名一个字符都不能错。** 是 `agnes-3.0-flash`，不是 `agnes-3.0-flash-xxx`，也不是首页展示的「Agnes 3.0 Flash」。填错的表现是连接测试失败，而不是报模型不存在，容易往 Key 上怀疑。

## 免费能撑多久

这是这篇里唯一没法定论的地方，因为官方自己有两套说法。

**说法一（FAQ）**：核心 AI 模型可以无限期免费使用，没有时间限制。

**说法二（定价页）**：「天使用户体验价」属于阶段性优惠，结束时间以平台公告和账户账单为准。同一页上，Agnes 3.0 Pro 的闲时优惠明确写到 2026-12-31 23:59:59 结束，Flash 的免费却没有给日期。

两条都是官方原文，我按保守的理解写：**当成限时免费来用，别把它当基础设施。**

## 我的看法

三段都是我自己的判断，不在官方文档里。

第一，这个模型的真实价值不是「免费」，是「512K 上下文 + 64K 输出还不要钱」。同样免费的额度，很多平台给的是小模型；这个至少是能塞进整个仓库的量级。

第二，把它当主力要谨慎。免费用户的 RPM 是动态的，忙的时候会被压下来，长任务跑到一半被限流很烦。我的用法是：日常写东西、查资料挂在 WorkBuddy 上随便用；真正要紧的批量任务，留一条付费通道兜底。

第三，如果你已经在用 WorkBuddy 或类似的客户端，加自定义模型这一步的收益最直接——同一个界面，同一个工作流，成本从「扣积分」变成「不扣」。这比单独开一个网页聊天窗口实用得多。

---

价格与规则以官网为准，以上数字于 2026-12-15 核对：[模型定价](https://agnes-ai.cn/zh-Hans/docs/pricing)、[Agnes 3.0 Flash 文档](https://agnes-ai.cn/zh-Hans/docs/agnes-30-flash)、[常见问题](https://agnes-ai.cn/zh-Hans/docs/faqs)。
