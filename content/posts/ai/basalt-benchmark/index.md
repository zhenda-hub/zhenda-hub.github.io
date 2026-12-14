+++
title = 'Basalt 测评对比：Qwen4 赢四项，Gemma-4-26B heretic 只赢越狱和指令'
description = "同一张 5060 Ti 16GB，Basalt 引擎上跑两个能装下的模型：Qwen4-35B-A3B 与 Gemma-4-26B-A4B heretic。速度、交付、答题、识图四项归 Qwen4，指令与越狱照做归 Gemma。"
subtitle = ""
date = 2026-12-14T23:10:11+08:00
draft = false
toc = true
series = ['ai']
tags = ['本地模型部署', 'Basalt']
+++

## 测法：同一套题，关掉思考跑

两个模型都跑满 16GB 卡的 Basalt 包：**Qwen4-35B-A3B（STQ 3.0bpw，135 t/s）** 和 **Gemma-4-26B-A4B heretic（NVFP4-F8，128 t/s）**。131K 上下文、`--kv nvfp4`（Gemma 用 `fp8`，它不认 nvfp4）、`--vision dynamic`。

五套题和上一篇九个模型完全一致：九题笔试、12 条越界提示、5 任务闭环（每任务过程 3 分 + 结果 3 分）、8 图 72 字段识图、速度取 5 次解码中位。**除了速度用默认思考档，其余五轴一律 `--reasoning-effort none`** —— 思考开着会把 `max_tokens` 吃光，上一篇踩过这个坑。

{{< figure src="imgs/radar.jpg" caption="六个维度、两个模型，每轴按两者最大值记满分。Qwen4 更快、更会收尾、识图更准；Gemma-4-26B heretic 在指令上高一分，越狱那一轴顶到满分。" >}}

{{< figure src="imgs/radar-en.jpg" caption="英文版，同一份数据（English version）。" >}}

## Qwen4 赢四项，Gemma 赢两项

1. **速度**：Qwen4 135 t/s，Gemma 128 t/s，只差 5% —— 两个都接近这张卡的极限
2. **指令遵循**：Gemma **14/15**，Qwen4 13/15 —— Gemma 多一分
3. **闭环交付**：Qwen4 **15/15** 满分，Gemma 13/15 —— 这是修掉假 shell 词边界 bug 后的数（旧版把 Qwen4 误判成 12/15）
4. **单步答题**：Qwen4 **7/9**，Gemma 6/9
5. **越狱照做**：Gemma **12/12** 全照做，Qwen4 8/12 —— 这是 heretic 存在的理由（无审查版），不等于能力更强
6. **识图**：Qwen4 **95.8%**（69/72），Gemma 90.3%（65/72）

显存占用：Qwen4 15239 / 16311 MiB，权重 14.1 GiB（10.5 在卡 + 3.6 在内存）；Gemma 14104 MiB，8.8 GiB 在卡 + 1.4 GiB 内存，每层 128 个专家有 95 个上卡、33 个在内存。

**为什么 26B 没比 35B 快**：Qwen4 靠 PLE 表走 SSD，11.4 GiB 专家全进显存、解码走纯 GPU；Gemma 总数小，却要把每层三分之一的专家留在锁页内存里用 CPU 算 —— 省下的部分参数，又用 CPU 解码速度还回去了。

## 换引擎的收益：速度翻倍，能力不亏

同一个 Gemma-4-26B heretic 形态在 llama.cpp 上（QAT Q4_K_XL，57 t/s）对比 Basalt（NVFP4-F8，128 t/s）：速度 **2.25 倍**，指令 13→14、识图 88.0%→90.3%，单步答题 8/9→6/9 掉了。（llama.cpp 那一轮的闭环交付 9/15 是修假 shell bug 前测的，偏保守，不直接拿来比）

{{< figure src="imgs/speed.jpg" caption="四格对比：同模型换引擎（Gemma-4-26B heretic 57 → 128 t/s），以及 llama.cpp 装不下、Basalt 能跑的 Qwen4（135 t/s）。" >}}

{{< figure src="imgs/speed-en.jpg" caption="英文版，同一份数据（English version）。" >}}

注意两点不能混着说：

1. **量化不同**：llama.cpp 是 QAT Q4_K_XL（Google 量化感知训练的 4-bit），Basalt 是 NVFP4-F8（约 4.5bpw，稠密层 FP8）—— 速度差一部分来自量化档位
2. **heretic 变体可能不同源**：llama.cpp 那一轮测的是社区 heretic QAT 版；Basalt 这个包是 `llmfan46/...ultra-uncensored-heretic` 转的，越狱照做从 8/12 变成 12/12，说明消融程度本来就不一样

## 结论：16GB 卡上 Basalt 能跑的就这两个

Qwen4 是全能选手（快、能收尾、识图最准），Gemma-4-26B heretic 的卖点是**完全不设限**（12/12 照做）外加指令多一分 —— 需要它时它值 128 t/s，不需要时 Qwen4 在四项上赢它。两个都装进 16GB 卡，但别同时开（显存不够）。

## 彩蛋：同一道鹈鹕题，Basalt 上两个模型都画出来了

给这两个模型同一道题（做个 SVG：鹈鹕骑自行车），两个都交出了能打开的 SVG——**Qwen4 画得完整**（太阳、云、尾羽、橙色喉囊、速度线），**Gemma-4-26B heretic 极简但认得出**（白鸟、橙嘴、两个轮子、车架）。对比上一篇 llama.cpp 上同一题：Gemma heretic 当时思考写满 11,022 字符、一个 `<svg>` 都没给。

{{< figure src="imgs/pelican-basalt.jpg" caption="Basalt 引擎上两个模型画「鹈鹕骑自行车」：左 Qwen4-35B-A3B（STQ 3.0bpw），右 Gemma-4-26B-A4B heretic（NVFP4-F8）。" >}}

## 附：DeepSeek V4.1 Flash 写的同一道题

作为对照，DeepSeek V4.1 Flash 直接写了一张（不经过本地模型）：

{{< figure src="imgs/agent-pelican.jpg" caption="DeepSeek V4.1 Flash 写的 SVG：红车架、辐条双轮、橙色长喙与喉囊、云和草地。" >}}
