+++
title = '个人 Token 消耗排行：四个公开榜单'
description = "四个还在更新的个人 Token 消耗榜单：榜首月消耗千亿级，附 OpenRouter 输入输出比实测与黎曼猜想消耗估算。"
subtitle = ""
date = 2026-12-24T03:24:35+08:00
draft = false
toc = true
series = ['ai']
tags = ['Token 消耗', 'AI 编程成本']
+++

> 你的 token 够用吗？Tokscale 榜首近 30 天 816.6B tokens，**个人月消耗早已到千亿级**；更狠的是黎曼猜想的证明，光成品就约 11 亿 tokens，按 agent 实测比例 6 周总消耗接近 1 万亿 tokens。

这几个公开榜单还在更新，数据都是本地 CLI 上报、非官方账单。

## 榜单

1. **Tokscale** — 2,700+ 人、全时段 202T tokens，可切月 / 周，另有模型榜和 agent 榜；榜首 Jeff Emanuel 全时段 6.523T（$3.11M）。[tokscale.ai/leaderboard](https://tokscale.ai/leaderboard)
2. **Tokens CLI** — 507 开发者、307B tokens，支持今日 / 周 / 月；榜首 Jason@HND 16.3B，pseudoyu 第 8（6.4B）。[tokens.ci/leaderboard](https://tokens.ci/leaderboard)
3. **Vibe Usage** — 中文，24H / 7D / 30D 总榜 100 名 + 30 个工具榜、16 个模型榜；榜首 yishuiliunian 15.0B。[vibefriends.com/rank](https://vibefriends.com/rank)
4. **tokenmaxxing** — 基于 ccusage 的本地 CLI；榜首 thevibecoder 30 天 $108,433 / 368.85B。[tokenmaxxing.sh](https://tokenmaxxing.sh)

## 榜上都有谁

Tokscale 前排有 Jeff Emanuel（Dicklesworthstone，AI 工具作者）、Kenan Sulayman（Hex-Rays 研究员，IDA 插件作者）、YeonGyu Kim（oh-my-opencode 作者）、Vincent Koc（OpenClaw 首席架构师）、Max Ghenis（PolicyEngine CEO）。各榜数字都是公价折算，不是真实账单，口径也不同，不能直接比。

## 榜外的牛人

Anthropic 数学家 Levent Alpöge 和 Claude 在约 6 周（10 月 6 日–11 月 16 日）内宣布完成黎曼猜想及广义黎曼猜想的证明，Lean 形式化代码约 1737 万行，对应克雷研究所 100 万美元悬赏。官方没有公布 token 消耗；光成品（1737 万行 Lean + 25 万页手稿）约 11 亿 tokens。

## 输入是输出的几倍

OpenRouter《State of AI 2026》的数据显示，agent 场景下输入远高于输出：

- 全平台付费流量 input:output 从年初 11.5:1 升到 11 月底 45.7:1
- 人类 key 全年约 8:1
- agentic key 从 1 月的 61:1 涨到 11 月的 94:1，10 月 agentic 用量里输入占 99%
- Claude Code 7 天样本：cache read 占 97% tokens

按 agent 的 94:1 反推：若输出 100 亿，输入约 9400 亿，6 周总计约 9500 亿 tokens，折合每月约 6800 亿。

## 谨防上当

网上流传的“证明黎曼猜想花了 $605,000”出自个人比价站 thepricer.org 自己拍的假设模型（输出 100 亿 + 输入 200 亿，输入按输出的 2 倍算），不是 Anthropic 或学术机构的数据。该页自己也写明是 reference budget；按 OpenRouter 实测的 94:1，2 倍假设差了两个数量级。看到这类数字，先看它的假设。

---

你的 token 消耗达标了吗？评论区报个数。
