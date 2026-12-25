+++
title = '个人 Token 消耗排行：四个公开榜单'
description = "四个还在更新的个人 Token 消耗榜单：榜首月消耗千亿级，附 OpenRouter 输入输出比实测与黎曼猜想成品估算。"
subtitle = ""
date = 2026-12-24T03:24:35+08:00
draft = false
toc = true
series = ['ai']
tags = ['Token 消耗', 'AI 编程成本']
+++

> 你的 token 够用吗？Tokscale 榜首近 30 天 816.6B tokens，**个人月消耗早已到千亿级**。更猛的是黎曼猜想的证明：官方没公布 token 消耗，光 Lean 形式化代码就约 1737 万行。

这几个公开榜单还在更新，数据都是本地 CLI 上报、非官方账单；榜单数字为 12 月 24 日抓取。

## 榜单

1. **Tokscale** — 2,700+ 人、全时段 202T tokens，可切月 / 周，另有模型榜和 agent 榜；榜首 Jeff Emanuel 全时段 6.523T（$3.11M）。[tokscale.ai/leaderboard](https://tokscale.ai/leaderboard)
2. **Tokens CLI** — 507 开发者、307B tokens，支持今日 / 周 / 月；榜首 Jason@HND 16.3B，pseudoyu 第 8（6.4B）。[tokens.ci/leaderboard](https://tokens.ci/leaderboard)
3. **Vibe Usage** — 中文，24H / 7D / 30D 总榜 100 名 + 30 个工具榜、16 个模型榜；榜首 yishuiliunian 15.0B。[vibefriends.com/rank](https://vibefriends.com/rank)
4. **tokenmaxxing** — 基于 ccusage 的本地 CLI；榜首 thevibecoder 30 天 $108,433 / 368.85B。[tokenmaxxing.sh](https://tokenmaxxing.sh)

## 榜上都有谁

- **Jeff Emanuel**（Dicklesworthstone）：AI 工具作者
- **Kenan Sulayman**：Hex-Rays 研究员，IDA 反编译插件作者
- **YeonGyu Kim**：oh-my-opencode 作者
- **Vincent Koc**：OpenClaw 首席架构师、MIT 讲师
- **Max Ghenis**：PolicyEngine CEO

各榜数字都是公价折算，不是真实账单，口径也不同，不能直接比。

## 榜外的牛人

- **Levent Alpöge**（Anthropic 数学家）和 Claude，约 6 周（10 月 6 日–11 月 16 日）宣布完成黎曼猜想及广义黎曼猜想的证明
- 证明：Lean 形式化代码约 1737 万行
- 悬赏：克雷研究所 100 万美元
- 消耗：官方未公布 token 消耗；成品估算约 11 亿 tokens（Lean 1737 万行 × 35 tokens/行 ≈ 6.1 亿 + 25 万页手稿 × 1946 tokens/页 ≈ 4.9 亿）
- 月消耗估算：11 亿 ÷ 6 周 × 4.33 ≈ 7.9 亿输出/月；按 agent 输入:输出 94:1 ≈ 745 亿输入/月，合计约 750 亿 tokens/月（只算成品，不含推理和返工）

## 输入是输出的几倍

OpenRouter《State of AI 2026》的数据显示，agent 场景下输入远高于输出：

- 全平台付费流量 input:output 从年初 11.5:1 升到 11 月底 45.7:1
- 人类 key 全年约 8:1
- agentic key 从 1 月的 61:1 涨到 11 月的 94:1，10 月 agentic 用量里输入占 99%
- 有人 7 天 Claude Code 样本：cache read 占 97% tokens（个人统计，非官方）

所以 agent 场景下输入 token 可以是输出的近百倍，只看输出量会差很远。

## 谨防上当

网上流传的“证明黎曼猜想花了 $605,000”出自个人比价站 thepricer.org 自己拍的假设模型，不是 Anthropic 或学术机构的数据；该页自己也写明是 reference budget。看到这类数字，先看它的假设。

---

你的 token 消耗达标了吗？评论区报个数。
