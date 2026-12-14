---
title: Daytona：官网写的 200 刀，免卡只能拿到一半
date: '2026-12-04'
lastmod: '2026-12-04'
summary: 注册不填卡就给 $100 算力、有效期一年；再绑一张卡才凑齐官网宣传的 $200。容器沙箱建机器不到一秒，1 核 1G 能跑六十二天；坑在 nproc 看到的是宿主机核数，不是你的配额。
related_cat: 云服务器·容器
related_slug: daytona-sandbox
tags:
- 免费额度
- 云服务器
- 使用方法
---

Daytona 的定价页挂着「$200 in free compute」，注册完钱包里却是 $100。差的那一半没消失，是藏在绑卡后面。把这条线捋清楚，比记那个 200 更重要。

![Daytona 定价页右侧仍写着 $200 in free compute，2026-12-14 截图](/images/blog/daytona-pricing.jpeg)

## 白给的那一半

不填卡，注册完邮箱验证就到账，钱包页明写着 No cards on file yet。$100 一年有效，按秒计费：1 核 1G 的机器一小时 $0.0666，换算下来约能连续跑六十二天；4 核 8G 能跑十二天半；一张 H100 四十个小时。

差的另一百，是钱包页顶上的一行小字：Connect a credit card to receive an additional $100 of credits。免卡 100、绑卡再 100，合起来才是宣传的那个数。它没骗人，但也没主动告诉你。

## 它给的到底是什么

建机器的速度是真快：从发出请求到返回 started 0.687 秒，冷启动 1.26 秒。但要注意它是容器沙箱，不是独立虚拟机——接口返回的字段写着 `sandboxClass: container`。

进机器敲 `nproc` 会看到 64 核、`free` 显示七百多 G 内存，那都是宿主机的，不是给你的。你的配额就是 1 核 1G 3G 盘。跑脚本、装依赖、试代码没问题；真要跑不受信任的东西，心里得有这个数。

两个使用细节：控制台创建按钮我点了三次都卡在转圈，换成建 API key 调接口一次就成；SDK 2.x 把接口挪了位置，老教程里的 `d.get()` 现在得写 `d.v0.get()`，照抄会报错。默认 15 分钟没人用自动停，7 天没动归档，都不删数据。

## 边界

免费额度用尽后按秒计费，续用要绑卡。境外服务，大陆访问没核实过。

官网：[daytona.io](https://www.daytona.io/)
定价页：[daytona.io/pricing](https://www.daytona.io/pricing)
