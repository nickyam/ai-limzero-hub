---
title: Altare：永久免费的 6G 内存，拆成四台小机器用
date: '2026-12-03'
lastmod: '2026-12-03'
summary: Always Free 给每个团队 6 GB 内存、150% CPU、10 GB 磁盘的共享池，最多拆四台服务器，另含对象存储、KV 和数据库；边界在伦敦节点、AI 调用和 Bolts 积分规则。
related_cat: 云服务器·容器
related_slug: altare
tags:
- 免费额度
- 云主机
- 使用方法
---

在 X 上刷到 Altare 的永久免费套餐，去官网把定价页和 FAQ 对了一遍。额度是真的，$0 每个团队一份，没有到期时间；几处和推文喊的不一样，值得先说清楚。

## 免费的是一块资源池

Always Free 给的不是一台固定配置的机器，是一个共享池：

| 资源 | 每团队额度 |
|---|---|
| 内存 | 6 GB |
| CPU | 150%（一个半核） |
| 磁盘 | 10 GB |
| 服务器 | 最多 4 台 |
| U3 对象存储 | 10 GB、5 个 bucket、出网免费 |
| KV | 1 GB，每月 300 万次读 |
| 数据库 | Postgres / MySQL / Valkey 各 1 个 |

![Altare 定价页的 Always Free 档，2026-12-15 截图](/images/blog/altare-always-free.jpeg)

推文说的「最多开 4 台」是把池子拆开分，不是每台都有 6G。想一台吃满 6 GB，或者拆成四台各 1.5 GB，都行。跑个机器人、API、脚本，或者开个 Minecraft 服，这套够用。

10 GB 磁盘要省着点，装完系统再拉几个大镜像就紧了，拿来做网盘或媒体库不现实。

## 三条容易看错的边界

**伦敦不是免费整机。** 官网把伦敦的完整 Linux 机器（Workstations）放在 Plus 套餐，$7.99 一个月；免费档能选的是标准节点，洛杉矶、法兰克福、赫尔辛基、曼谷这些。Workstations beta 在免费档也有名额，但只有前 30 个加入的人，超额部分要绑卡按量付费。

**AI 模型另算钱。** 免费的是机器、存储和数据库，模型调用要买 API credit 或 $10 一个月起的 Token Plan。推文里没提这条。

**Bolts 积分有规矩。** 250 bolts 折 1 美元，签到、保持活跃、拉人都能攒，换永久扩容（1 GB 内存约 222.75 bolts）。但领奖励和进商店要绑 Discord，官网条款写明一人一号，批量小号刷分会被清积分甚至封号。推文教的那招「把链接丢给 AI 帮你自动注册开机」，正好踩在这条线附近。

## 怎么开

console.altare.gg 注册，邮箱或 Discord 都行。控制台 Home 页的 Plan usage 能看到额度，点 Create app 挑模板，Node.js、Python、Discord bot、Minecraft 都在列。想攒永久扩容就去设置里绑 Discord。

有一点要如实说：我核查的当下 console.altare.gg 返回 503，没能亲自走一遍注册流程，「不要卡」这条来自原作者的实测和官网 FAQ（写着 Every team starts on the Always Free plan、Plus is entirely optional），没有官方页面明示，以官网为准。

官网：[altare.gg](https://altare.gg)
定价页：[altare.gg/en/pricing](https://altare.gg/en/pricing)
