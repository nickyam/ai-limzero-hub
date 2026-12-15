---
title: 魔搭 ModelScope：国内直连的免费模型 API，一天 250 魔粒怎么花
date: '2026-12-03'
lastmod: '2026-12-03'
summary: API-Inference 免费用、OpenAI 与 Anthropic 双接口、26 万+ 模型；门槛是绑阿里云账号并实名，额度按调用次数扣魔粒，不适合高并发线上业务。
related_cat: 大模型API
related_slug: modelscope
tags:
- 免费额度
- 大模型
- 使用方法
---

找免费大模型 API 的时候，魔搭 ModelScope 是个容易被低估的地方。国内直连、OpenAI 兼容接口、26 万多个模型，API-Inference 本身免费。这篇把免费额度、接入条件和两个 Agent 的配置放在一起讲。

## 免费额度怎么算

API-Inference 的算力由阿里云出，调用免费，额度分两层。第一层是每个模型自己的每日调用上限，随平台资源动态调整，另有秒级并发限流；第二层是超出后用魔粒兑换。

魔粒每天登录领 200，绑定阿里云账号再 +50，合起来 250。调用时按模型档位扣：轻量 0.5 粒/次、主流 1 粒/次、旗舰 2 粒/次，按调用次数算，不看 token 数。一天 250 粒大约是主流模型 250 次调用。魔粒分短期（24 小时）和长期（90 天）两种，前者过期很快，别囤。

![魔搭「魔粒体系说明」文档页，2026-12-15 截图](/images/blog/modelscope-molige.jpeg)

这里有个前提容易被攻略略过：要用 API，得先绑定阿里云账号并完成实名认证，在「我的 → 访问令牌」创建 Access Token。绑定授权时要选「全部权限」，只勾只读会授权失败。

## 三件套进 Agent

API-Inference 同时提供 OpenAI 兼容（`/v1`）和 Anthropic 兼容接口。拿到 Token 后，把接口地址、Token、模型名填进 Agent 配置即可。

Claude Code 改 `~/.claude/settings.json`：

```json
{
  "env": {
    "ANTHROPIC_BASE_URL": "https://api-inference.modelscope.cn",
    "ANTHROPIC_API_KEY": "ms-你的 Access Token",
    "ANTHROPIC_MODEL": "ZhipuAI/GLM-5.3-Flash",
    "ANTHROPIC_DEFAULT_HAIKU_MODEL": "ZhipuAI/GLM-5.3-Flash"
  }
}
```

opencode 在 `opencode.jsonc` 的 `providers` 里加一项，package 填 `aisdk:@ai-sdk/openai-compatible`，baseURL 填 `https://api-inference.modelscope.cn/v1/`，模型名写 `Qwen/Qwen3.8-27B` 这种 Model-Id。其他支持自定义接口的 Agent 同理。

当前支持调用的模型清单可以直接访问 `https://api-inference.modelscope.cn/v1/models`，不用 Key 就能看。注意并非所有热门模型都在免费列表里，早期模型也会慢慢下架，调用前确认一下。

## 边界在哪

免费调用是动态限速的，目标是保障单个开发者日常使用，不要拿来做高并发或有 SLA 要求的线上业务。真有这类需求，走 API-Provider 绑定外部 API 或直接用商业平台。

生图是另一套入口：AIGC 专区（`modelscope.cn/aigc/models`）的文生图模型，网页上先试效果，要接进日常工具可以挂一个 MCP 服务，让 AI 直接调 `modelscope_image_generate` 生成并保存到本地。这部分同样消耗魔粒。

官网：[modelscope.cn/models](https://modelscope.cn/models)
魔粒规则：[modelscope.cn/docs/magicube/intro](https://modelscope.cn/docs/magicube/intro)
