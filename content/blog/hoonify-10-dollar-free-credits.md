---
title: Hoonify：新号 $10 额度，目录里只有四个模型，GLM-5.3 最贵
date: '2026-12-15'
lastmod: '2026-12-15'
summary: 美国 Hoonify 给新云账号 $10 额度，预付费制、不绑卡、按目录价扣。目录只有四款开源模型：GLM-5.3 输入 $1.40 / 输出 $4.40，Inkling-Small、Gemma-4-31B-it、Qwen3.6-27B。$10 按 2 万输入 + 1 千输出、八成命中缓存的 Agent 口径约 776 轮；缓存全不命中只剩 309 轮。文档里模型名、Key 前缀、图片输入三处对不上。
related_cat: 大模型API
related_slug: hoonify
tags:
- 免费额度
- 大模型
- 使用方法
---

这家的「免费」不是免费套餐，是一笔预付费余额：新云账号送 $10，按目录价扣，用完为止。想拿它长期顶着用不现实，但用来把满血 GLM-5.3 摸一遍、或者接进 Claude Code 试试手感，$10 是够的。

先把关键前提说清楚：目录只有四款模型，不是几百个。

## 免费额度是什么形状

| 项 | 口径 |
|---|---|
| 额度 | $10，新云账号一次性 |
| 计费 | 预付费，按目录价逐 token 扣 |
| 绑卡 | 不需要 |
| 模型 | 四款开源模型，见下表 |
| 端点 | OpenAI 兼容 + Anthropic 兼容（Claude Code 用后者） |
| 过期 | 官方没写 |

官方定价页 FAQ 的原话是 `Every new Cloud account gets $10 in credits for AI`，计费那条写的是 `buy credits in advance, spend them at catalog rates` 和 `You can never owe more than you've loaded`——额度用完就停，不会透支到卡上，何况本来也没绑卡。

![Hoonify 定价页 FAQ：计费方式与免费额度，2026-12-15 截图](/images/blog/hoonify-pricing-faq.jpeg)

额度多久过期、活动什么时候截止，页面上都没有。要拿它做个长期项目的话，这算一个不确定性。

顺带一条比额度更有用的：FAQ 里写明云上默认零数据留存，prompts 与输出不用于训练。

## 目录里只有四个模型

| 模型 | 模型 ID | 输入 | 输出 | 缓存 | 上下文 |
|---|---|---|---|---|---|
| GLM-5.3 | `zai-org/GLM-5.3` | $1.40 | $4.40 | $0.18 | 1M |
| Inkling-Small | `thinkingmachines/Inkling-Small` | $0.50 | $1.20 | $0.10 | 256K |
| Gemma-4-31B-it | `google/gemma-4-31B-it` | $0.12 | $0.38 | $0.09 | 256K |
| Qwen3.6-27B | `Qwen/Qwen3.6-27B` | $0.32 | $3.20 | $0.15 | 262K |

（单位：美元 / 百万 token，2026-12-15 取自官网目录。）

![Hoonify 目录页：四款模型的输入 / 输出 / 缓存单价，图源公众号「大模型踩坑日记」2026-12-14 发文](/images/blog/hoonify-catalog.jpeg)

GLM-5.3 是智谱的旗舰，744B 参数的 MoE，实际激活 40B，1M 上下文。它是这四款里最贵的一个，也是唯一配得上「旗舰」两个字的。

Gemma-4-31B-it 是四款里最便宜的，输入价只有 GLM 的十二分之一。Qwen3.6-27B 的定价形状有点反常：输出价是输入价的十倍，长回答会烧得比别家快。

Inkling-Small 目录页写它支持文本、图像、音频输入，但兼容性文档又说图片输入会被拒——这两处对不上，见后面一节。

## 十美元能跑多少

先把极端情况摆出来：$10 全喂输入、或全拿去生成，各能跑多少 token。

| 模型 | 全输入 | 全输出 |
|---|---|---|
| GLM-5.3 | 7.1M | 2.27M |
| Inkling-Small | 20.0M | 8.33M |
| Gemma-4-31B-it | 83.3M | 26.3M |
| Qwen3.6-27B | 31.2M | 3.12M |

但没人这样用。按跑 Agent 的常见形状算更实际：一轮 2 万输入（其中八成命中缓存）+ 1 千输出。

| 模型 | 一轮 | $10 约能跑 |
|---|---|---|
| GLM-5.3 | $0.0129 | 776 轮 |
| Inkling-Small | $0.0048 | 2083 轮 |
| Gemma-4-31B-it | $0.0023 | 4348 轮 |
| Qwen3.6-27B | $0.0069 | 1453 轮 |

缓存在这里不是小数点后的差别。同样一轮在 GLM-5.3 上：八成命中是 $0.0129，完全没命中是 $0.0324，差两倍半，行数从 776 掉到 309。第一次把大文件塞进上下文的那些轮，就是按后者走的。

所以「$10 够不够」取决于两件事：用哪个模型，以及上下文重复利用得好不好。GLM-5.3 上认真调一个项目，七百多轮够用；要是每次都重读十万行的仓库，三四百轮就到底了。

## 怎么接

OpenAI SDK 换两行就行，地址是 `https://api.hoonify.ai/v1`：

```python
import os
from openai import OpenAI

client = OpenAI(
    base_url="https://api.hoonify.ai/v1",
    api_key=os.environ["HOONIFY_API_KEY"],
)

resp = client.chat.completions.create(
    model="zai-org/GLM-5.3",
    messages=[{"role": "user", "content": "你好"}],
)
print(resp.choices[0].message.content)
```

接 Claude Code 走的是它的 Anthropic 兼容端点，三个环境变量：

```bash
export ANTHROPIC_BASE_URL="https://api.hoonify.ai/"
export ANTHROPIC_AUTH_TOKEN="你的 Key"
export ANTHROPIC_MODEL="zai-org/GLM-5.3"
claude
```

这里有个容易踩的地方：要写 `ANTHROPIC_AUTH_TOKEN`，别顺手写成 `ANTHROPIC_API_KEY`。文档只给了前者，也就是 Bearer 头这种走法。

拿 Key 之前还有一个前置动作：先订阅一个模型。Key 是在订阅页创建的，而且只显示一次——服务端只存哈希，丢了只能重新生成。

## 文档里对不上的地方

官网文档像是好几拨人先后写的，接之前心里有个数，能少折腾半小时。

![Hoonify 兼容性文档的支持范围表，图源公众号「大模型踩坑日记」2026-12-14 发文](/images/blog/hoonify-docs-compat.jpeg)

**模型名不能照抄示例。** 快速开始、chat completions、Claude Code 三个页面的例子全是 `deepseek-ai/DeepSeek-V4-Pro`，可目录里现在一款 DeepSeek 都没有。文档自己也写了「把 model 换成你订阅里的 Model ID」——先调一次 `/v1/models`，返回什么用什么。

**Key 的前缀三处不一样。** 快速开始写 `hoon_...`，认证页写 `hooni_...`，更新日志又说新格式是 `hoon_sk_live_`。不影响使用，整串复制就行，但别拿前缀去写校验逻辑。

**图片输入自相矛盾。** 兼容性文档明确写当前的 API 会拒绝带 `image_url` 的内容块（Roadmap 里），而目录页又给 Qwen3.6-27B 标了原生视觉编码器、给 Inkling-Small 标了图像输入。以兼容性文档为准更稳妥：现在别指望视觉。

**上下文长度两套数字。** 定价页四款都写 1M，目录页写 Gemma 256K、Qwen 262K。目录页更细，按它理解。GLM-5.3 的 1M 两边一致。

**域名也已经换了。** `hoonify.ai` 现在 301 跳到 `hoonify.com`，`docs.hoonify.ai` 打不开，文档在 `hoonify.com/docs` 下。API 端点还是 `api.hoonify.ai`。

## 我的看法

三段都是我自己的判断，不在官网里。

第一，这家的价值在 GLM-5.3，不在那十美元。四款模型里三款是能自己找地方免费跑的开源小模型，唯一有门槛的就是 744B 的旗舰。如果你本来就想试它，$10 是最省事的入口；如果只是想找个免费 API 顶着跑，用完就得走。

第二，别把 $10 当额度池规划。它一次性、不重置、过期时间都没写，适合「一次性验证一件事」，不适合当日常依赖。真要长期用，得接受按目录价付费，而这个价不算便宜。

第三，先跑 `/v1/models` 再写代码。文档的示例模型名已经和目录脱节，照着抄会直接报模型不存在，排查起来还容易怀疑到 Key 上。

---

价格与规则以官网为准，以上数字于 2026-12-15 核对：[定价页](https://www.hoonify.com/pricing)、[模型目录](https://www.hoonify.com/catalog)、[兼容性文档](https://www.hoonify.com/docs/sdks/openai-compatibility)。
