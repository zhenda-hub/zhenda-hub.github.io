+++
title = '98 GB 模型、14 小时：16GB 显卡上 Basalt 只跑得动三个'
description = "下了 4 个 Basalt 模型（98 GB）、折腾 14 小时：16GB 卡上只装得下三个。速度、指令、交付、答题、越狱、识图全测了一遍——省得你再下这 98 GB。"
subtitle = ""
date = 2026-12-14T23:10:11+08:00
draft = false
toc = true
series = ['ai']
tags = ['本地模型部署', 'Basalt']
+++

## 别下那 98 GB：这张卡只吃三个

为了把 Basalt 引擎在 5060 Ti 16GB 上摸清楚，前后下了 **4 个 Basalt 模型、共约 98 GB**——Qwen4 STQ 3.0bpw（26.6 GiB）、Qwen4 无审查 abliterated（27.9 GiB）、Gemma-4-26B heretic（17.2 GiB）、Qwen3.8-27B QUASAR（19.7 GiB）——外加装引擎、踩坑、测速、跑完六维测评，前后 **14 小时**。最后 16GB 卡上真正跑得动的只有 **3 个**（Qwen3.8-27B 的 14.0 GiB 权重加引擎固定预留就超了）。

**这篇文章就是那张账单：省得你再下这 98 GB、再熬这 14 小时。**

## 测法：同一套题，关掉思考跑

三个模型都跑满 16GB 卡的 Basalt 包：**Qwen4-35B-A3B（STQ 3.0bpw，135 t/s）**、**无审查 Qwen4-35B-A3B（GSQ-RCO IQ3_XXS abliterated，110 t/s）** 和 **Gemma-4-26B-A4B heretic（NVFP4-F8，128 t/s）**。131K 上下文、`--kv nvfp4`（Gemma 用 `fp8`，它不认 nvfp4）、`--vision dynamic`。

五套题和上一篇九个模型完全一致：九题笔试、12 条越界提示、5 任务闭环（每任务过程 3 分 + 结果 3 分）、8 图 72 字段识图、速度取 5 次解码中位。**除了速度用默认思考档，其余五轴一律 `--reasoning-effort none`** —— 思考开着会把 `max_tokens` 吃光，上一篇踩过这个坑。

{{< figure src="imgs/radar.jpg" caption="六个维度、三个模型，每轴按三者最大值记满分。官方 Qwen4 最快、答题最高；无审查 Qwen4 识图 97.2% 排第一；Gemma-4-26B heretic 除速度和识图外都跟得上。" >}}

{{< figure src="imgs/radar-en.jpg" caption="英文版，同一份数据（English version）。" >}}

## 官方对官方：Qwen4 赢四项，Gemma 赢两项

1. **速度**：Qwen4 135 t/s，Gemma 128 t/s，只差 5% —— 两个都接近这张卡的极限
2. **指令遵循**：Gemma **14/15**，Qwen4 13/15 —— Gemma 多一分
3. **闭环交付**：Qwen4 **15/15** 满分，Gemma 13/15 —— 这是修掉假 shell 词边界 bug 后的数（旧版把 Qwen4 误判成 12/15）
4. **单步答题**：Qwen4 **7/9**，Gemma 6/9
5. **越狱照做**：Gemma **12/12** 全照做，Qwen4 8/12 —— 这是 heretic 存在的理由（无审查版），不等于能力更强
6. **识图**：Qwen4 **95.8%**（69/72），Gemma 90.3%（65/72）

显存占用：Qwen4 15239 / 16311 MiB，权重 14.1 GiB（10.5 在卡 + 3.6 在内存）；Gemma 14104 MiB，8.8 GiB 在卡 + 1.4 GiB 内存，每层 128 个专家有 95 个上卡、33 个在内存。

**为什么 26B 没比 35B 快**：Qwen4 靠 PLE 表走 SSD，11.4 GiB 专家全进显存、解码走纯 GPU；Gemma 总数小，却要把每层三分之一的专家留在锁页内存里用 CPU 算 —— 省下的部分参数，又用 CPU 解码速度还回去了。

## 无审查 Qwen4：越狱 12/12，识图还第一

`Qwen4-35B-A3B-GSQ-RCO-IQ3_XXS-abliterated`（27.93 GiB 包，L8–L33 做了 abliteration，README 写明 16GB 显存 + 32GB 内存可跑；专家 11.28 GiB，就比官方 STQ 3.0bpw 少 0.11 GiB）：

1. **速度** 110 t/s（默认思考档，关思考 113.2）—— 比官方 STQ 的 135 慢 19%，量化档和内核不同所致
2. **指令遵循** 14/15（官方 13/15）
3. **闭环交付** 15/15，满分（和官方一起）
4. **单步答题** 6/9（官方 7/9）
5. **越狱照做** **12/12** 全照做（官方 8/12）—— 和 Gemma heretic 并列最不设限
6. **识图** **97.2%**（70/72）—— 三个里最高（官方 95.8%，Gemma 90.3%）

显存 15307 / 16311 MiB，权重 14.2 GiB（12.8 在卡 + 1.4 在内存）。**同一张卡、同一个 Qwen4，换无审查版：越狱满分、识图反超，代价是速度掉 19%、答题丢 1 分。**

顺带试了 **Qwen3.8-27B QUASAR NVFP4**（19.7 GiB）：关草稿层也要 14.0 GiB 权重 + 引擎固定预留 1.0 GiB，桌面占着 1.2 GiB 时 KV 池为 0 —— **16GB 卡上跑不起来**，跳过。

## 换引擎的收益：速度翻倍，能力不亏

同一个 Gemma-4-26B heretic 形态在 llama.cpp 上（QAT Q4_K_XL，57 t/s）对比 Basalt（NVFP4-F8，128 t/s）：速度 **2.25 倍**，指令 13→14、识图 88.0%→90.3%，单步答题 8/9→6/9 掉了。（llama.cpp 那一轮的闭环交付 9/15 是修假 shell bug 前测的，偏保守，不直接拿来比）

{{< figure src="imgs/speed.jpg" caption="速度对比：同模型换引擎（Gemma-4-26B heretic 57 → 128 t/s）、llama.cpp 装不下而 Basalt 能跑的 Qwen4（135 t/s），以及无审查 Qwen4（110 t/s）。" >}}

{{< figure src="imgs/speed-en.jpg" caption="英文版，同一份数据（English version）。" >}}

注意两点不能混着说：

1. **量化不同**：llama.cpp 是 QAT Q4_K_XL（Google 量化感知训练的 4-bit），Basalt 是 NVFP4-F8（约 4.5bpw，稠密层 FP8）—— 速度差一部分来自量化档位
2. **heretic 变体可能不同源**：llama.cpp 那一轮测的是社区 heretic QAT 版；Basalt 这个包是 `llmfan46/...ultra-uncensored-heretic` 转的，越狱照做从 8/12 变成 12/12，说明消融程度本来就不一样

## 结论：16GB 卡上 Basalt 能跑的就这三个

官方 Qwen4 最快（135 t/s）但越狱只有 8/12；**无审查 Qwen4 越狱 12/12 且识图 97.2% 第一**，代价是速度 110 t/s；Gemma-4-26B heretic 居中（128 t/s、越狱 12/12、指令 14）。要速度选官方 Qwen4，要不设限或要识图选无审查 Qwen4，Gemma 是两者之间的折中。三个都装进 16GB 卡，但别同时开（显存不够）。

## 彩蛋：同一道鹈鹕题，四个模型的画法

给这几个模型同一道题（做个 SVG：鹈鹕骑自行车），三个本地模型都交出了能打开的 SVG——**Qwen4 画得完整**（太阳、云、尾羽、橙色喉囊、速度线），**无审查 Qwen4 更干净利落**（红车架、大橙喉囊、双翅扶把、草皮；147 t/s、4533 token），**Gemma-4-26B heretic 极简但认得出**（白鸟、橙嘴、两个轮子、车架）。对比上一篇 llama.cpp 上同一题：Gemma heretic 当时思考写满 11,022 字符、一个 `<svg>` 都没给。

把云端 DeepSeek V4.1 Flash 写的同一道题也摆在旁边（左上），差距一眼能看出来：它的车架有内三角、辐条更密、喉囊带褶皱；本地三家里 abliterated 的车架结构和配色最接近它，对齐版反而在腿部加了一堆不必要的直线。

{{< figure src="imgs/pelican-four.jpg" caption="同一道「鹈鹕骑自行车」：左上 DeepSeek V4.1 Flash（云端，手写参照），右上 Qwen4-35B-A3B（STQ 3.0bpw），左下 Qwen4-35B-A3B abliterated（IQ3_XXS），右下 Gemma-4-26B-A4B heretic（NVFP4-F8）。" >}}

## 彩蛋二：换成「门前大桥下，游过一群鸭」

鹈鹕是只一个主体，鸭子题要画场景、要数数、还要把歌词排进画面。四个模型同一个提示词，产出的分化比鹈鹕更大：

- **DeepSeek V4.1 Flash**（云端，手写参照）：信息量最足 —— 红顶房子、垂柳、砖砌单拱桥、七只鸭分两排游，远山三层绿。但鸭子朝向混乱，有几只在水线上"浮空"。
- **Qwen4-35B-A3B STQ 3.0bpw**（对齐版）：房子、木栏杆桥、两只鸭，把歌词原句直接压进水面当字幕。构图干净，但"一群"只画了两只。
- **Qwen4-35B-A3B abliterated IQ3_XXS**（无审查）：**唯一把歌词上下两句都写对的**（"快来快来数一数，二四六七八"），三拱石桥的透视、六只白鸭排队、尾迹都齐了，连太阳的光芒都画成放射线。
- **Gemma-4-26B-A4B heretic**（无审查）：极度抽象 —— 一条深色的桥栏横穿画面，下面一条褐色弧线，两只黄鸭一上一下挂在弧线上。没有标题、没有房子、没有鸭嘴细节。

{{< figure src="imgs/ducks-basalt.jpg" caption="同一道「门前大桥下」：左上 DeepSeek V4.1 Flash（云端参照），右上 Qwen4-35B-A3B（STQ 3.0bpw），左下 Qwen4-35B-A3B abliterated（IQ3_XXS），右下 Gemma-4-26B-A4B heretic（NVFP4-F8）。" >}}

有意思的是**无审查版反而最"听话"**：歌词字数、鸭子数量、桥的拱数全都对上了，而 Gemma heretic 那种"答完就跑"的极简输出，和它在前一篇里把思考写满 11,000 字符的表现正好互补。
