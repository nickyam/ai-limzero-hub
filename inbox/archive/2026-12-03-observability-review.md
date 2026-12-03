# AI 观测·评测 分类补录复核（2026-12-03）

第 10 类 `AI观测·评测` 上线当天留下的 5 个候选，逐个打开官方定价页核实。
**3 条入库（187 → 190），2 条否掉。**

## 一、入库

| 资源 | 免费档（官方页面原文取数） | free_type | 出处 |
|---|---|---|---|
| AgentOps | Basic $0，每月 5,000 events；含框架无关 SDK、400+ 模型成本追踪、会话回放 | 每月重置 | agentops.ai 首页 `#pricing` |
| Weights & Biases Weave | Free $0，每月 1 GB Weave 摄取、5 GB 存储、最多 5 个 model seats | 永久免费 | wandb.ai/site/pricing |
| Confident AI（DeepEval） | Free Forever $0：2 席位、1 项目、**每周 5 次测试运行**、1 GB-month spans；DeepEval 库 Apache-2.0，本地不限次 | 永久免费 | confident-ai.com/pricing |

三家的计量单位仍各不相同（event / 摄取字节 / 测试运行次数），与这一类的既有口径一致：`quota` 必写「按什么计、免费多少、留几天」，只写「有免费档」不算。

## 二、否掉

### Galileo — 免费档已不再公开
- `galileo.ai/pricing` 现在 **301 → `splunk.com/en_us/products/pricing.html#agent-observability`**，Galileo 自己的 Free / Pro / Enterprise 三档已撤下（2026-10 起）。
- 首页也已换成 Splunk 品牌，唯一还叫「Free edition」的按钮指向 Splunk Observability Cloud（限 15 台主机），那是另一条产品线，不是 Galileo 的 5,000 traces。
- 背景：Cisco 2026-04-09 宣布收购、05-22 完成，团队并入 Splunk，对外叫 Splunk Agent Observability，$100/月起、按年计、以 120 万 spans/年 起售。
- 结论：**不收**。第三方目录仍在传「Free 5,000 traces/月」，那是收购前的旧页；照着写就是编数字。
- 若以后要收，应作为「Splunk Agent Observability」条目重新核实，而不是沿用 Galileo 的旧额度。

### Helicone — 新注册已关闭
- 登录页原文：**「Helicone is no longer part of Mintlify / New signups are disabled. Details to come soon.」**（2026-12-03 实测）。
- 时间线：2026-03-03 Mintlify 收购并转入维护模式、同日关闭新注册；2026-10-19 站点声明已不属于 Mintlify，且未公布新归属。
- Hobby 档（10,000 请求/月、1 GB 存储、1 席位、7 天留存）只对存量账号有效，新读者领不到。
- 结论：**不收**。Apache-2.0 自托管仍然可用，但那是「自己部署一套 Supabase + ClickHouse」的运维活，不属本站「点开就能领」的范围。

## 三、顺带修正

- Confident AI 起初打了 `开源` 标签，已撤：开源的是 DeepEval 这个库（Apache-2.0），云端平台本身闭源、不能自托管，留在「开源」筛选里会误导。
- 记一笔：W&B 已被 CoreWeave 收购，定价页品牌正在向 CoreWeave Forge 迁移，条目 remark 里已提示「下单前看清合同主体」。

## 四、验证

- `validate.py`：190 条 / ERROR 0 / WARN 1（huggingface.co 同域双条，历史已知）。
- 6 个 official/rule 链接实测 200；390px 无横向溢出；分类页 14 条、14 个 NEW 徽章。
- search-index 355 → 358；pick 187 → 190；sitemap 212 → 215；构建 242 页。
