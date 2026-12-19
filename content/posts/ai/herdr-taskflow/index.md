+++
title = 'herdr-taskflow：让多个编码 Agent 同题竞争，Manager 只出报告'
description = "一个 Herdr 插件：同一个任务交给 Claude Code、Codex、OpenCode、pi 等不同 agent 各做一遍，先审计划再并发执行，最后由 Manager 实名对比并写报告，决策权留给你。"
subtitle = ""
date = 2026-12-19T14:55:22+08:00
draft = false
toc = true
featureimage = "featured.jpg"
series = ['ai']
tags = ['多智能体协作', '任务编排']
+++

**herdr-taskflow 是一个 Herdr 插件：把同一个任务交给 Claude Code、Codex、OpenCode、pi 等不同 agent 各做一遍，先审计划，再并发执行，最后由 Manager 实名对比、写出 `report.md`。** 它不是让一个 Agent 多想几套方案，而是让不同 CLI 在自己的 tab 里真正同题竞争。Manager 只负责招人、派活、收结果和写报告，**最后拍板的仍然是你**。

## 它解决什么问题

同一个模型自己提三个方案，往往共享同一套盲区；换一个 CLI、换一套模型、换一个工具链，解法才会真的不一样。

但把多个编码 Agent 同时开出来，新的问题很现实：谁来做、做到哪一步、产物放哪、谁说了算。herdr-taskflow 把这些固定成一条流水线：**Manager 管流程，人只做决定**。

## 流程：总-分-总，先计划再执行

1. **总**：按 `ctrl+b` 再按 `m` 打开 Manager tab，告诉它任务、用哪些 Agent、思考级别；Manager 在 `~/herdr-tasks/` 建任务目录，写一份所有 worker 共用的 `task.md`。
2. **分**：每个 worker 一个独立 tab、独立工作目录 `outbox/<worker>/`。**第一次只写计划 `plan.md`，不执行**；你看完提意见就继续改，直到你说同意才开始执行，结果写到 `outbox/<worker>/result.md`。
3. **总**：所有 worker 结果都到齐（少一个都不开始对比），Manager 按 **worker 实名** 对比——不匿名、不打分——列出各自优缺点，选出赢家或给合并建议，写进 `report.md`。

> **`report.md` 只供参考，最终由你定夺。** Manager 不会替你改项目文件，也不会自动提交。

## 它不做什么

这个插件只做「同一项工作，多个不同 Agent 竞争」，用来提高质量；「不同工作分给多个同类 Agent」来提高速度的那种并行，很多 Agent 已经原生做了，这里不做重复造轮子。

目前隔离方式只做 workspace（每个 worker 自己的目录），worktree 隔离还在 TODO。

## 一次真实运行

我拿一个真实任务试了：做一个可第三人称漫游的 3D 海滨游乐园，要求达到一定规模、质感和交互。

Claude Code、Codex、OpenCode、pi 各自先交计划，我确认后并发开工。最后 Manager 把四家的园区尺度、地标高度、碰撞体、NPC 数量、交互种类、截图、FPS、控制台报错全部摆进报告里对比，选了 **w-claude** 为赢家，同时给了 w-opencode、w-codex、w-pi 各自的备选定位和一份合并建议。

关键不是「谁赢了」，而是每个判断都能回到 `outbox/<worker>/` 里的计划、结果、截图和代码——**证据是文件，不是口头汇报**。

## 安装与快捷键

需要 Herdr 和 Python 3：

```bash
herdr plugin install zhenda-hub/herdr-taskflow
```

在 Herdr 的 `config.toml` 里绑两个快捷键：

```toml
[[keys.command]]
key = "prefix+m"
type = "plugin_action"
command = "zhenda.taskflow.start-manager"
description = "Start Manager tab"

[[keys.command]]
key = "prefix+e"
type = "plugin_action"
command = "zhenda.taskflow.end-task"
description = "End task"
```

`prefix` 默认是 `ctrl+b`。按 `ctrl+b` 再按 `m` 开 Manager，结束任务按 `ctrl+b` 再按 `e`——worker tab 会关闭，产物保留。

适合的任务类型：新项目、架构方案、调研、代码评审这类需要多视角竞争的场景。项目地址：

<https://github.com/zhenda-hub/herdr-taskflow>
