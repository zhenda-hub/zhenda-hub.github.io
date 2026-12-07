+++
title = 'DeepSeek Harness 报错 workspaceController unavailable：改一个 JSON 就修好'
description = "报错里的 workspaceController 是服务名，不是插件名。workspace.json 里一个 session 被两个工作区同时认领，校验抛异常，服务压根没注册上。"
subtitle = ""
date = 2026-12-08T00:40:00+08:00
draft = false
toc = true
series = ['system']
tags = ['状态文件损坏', '插件服务', 'DeepSeek Harness']
featureimage = "featured.webp"
+++

打开 DeepSeek Harness，工作区列表是空的，任何工作区操作都报这一句：

```
workspace create failed: gateway/service-unavailable:
typert gateway: workspace/create:
active Service "workspaceController" is unavailable
```

## 原因

`workspaceController` 是**服务名**，不是插件名。它"不可用"不是没装，是启动时被抛异常打断，没注册上。

启动顺序是三段：打开存储域 → 校验状态 → 注册服务。校验那步有 5 条规则，任一条不满足就抛：

1. 注册表顺序里不能有重复 id
2. 顺序里的 id 必须在实体表里存在
3. 实体表里不能有顺序外的孤儿
4. 同一个路径不能被两个工作区认领
5. **同一个 session 不能被两个工作区同时认领**

我的 `~/.dsh/storages/workspace.json` 踩的是第 5 条：

```
workspace domain is inconsistent:
session 'session-…' is accounted by both
workspace 'e8626682…' and '2ee0c242…'
```

初始化抛异常 → 服务没注册 → 所有依赖它的插件卡在 pending → 任何 workspace 调用一律回 `service-unavailable`。网络、密钥、插件版本全程没参与。

脏记录是哪一条，看三处就知道：`createdAt` 和 `updatedAt` 是同一个整点毫秒值、`sessionIds` 是从另一个工作区原样复制的、它指向的目录**在磁盘上根本不存在**。

## 修

先退出应用。它是内存状态的写入方，进程还在的话你改完会被下一次落盘冲掉。

```javascript
// fix-workspace-json.js — node fix-workspace-json.js [文件路径]
const fs = require('fs');
const file = process.argv[2] || `${process.env.USERPROFILE}\\.dsh\\storages\\workspace.json`;
const s = JSON.parse(fs.readFileSync(file, 'utf8'));
fs.writeFileSync(`${file}.bak.${Date.now()}`, JSON.stringify(s, null, 2));

const t = s.tables.workspaces, log = [];
s.global.workspaceIds = s.global.workspaceIds.filter(id => {
  if (t[id]) return true;
  log.push(`删顺序里的幽灵 id: ${id}`); return false;
});
s.global.workspaceIds = [...new Set(s.global.workspaceIds)];
for (const id of Object.keys(t)) {
  if (s.global.workspaceIds.includes(id)) continue;
  log.push(`删孤儿实体: ${id}`); delete t[id];
}

const claimed = new Map();
for (const id of s.global.workspaceIds) {
  const r = t[id];
  r.sessionIds = (r.sessionIds || []).filter(sid => {
    if (claimed.has(sid)) { log.push(`session ${sid} 从 ${id} 移除`); return false; }
    claimed.set(sid, id); return true;
  });
  if (!fs.existsSync(r.path)) log.push(`注意: 路径不存在 ${id} -> ${r.path}`);
}
fs.writeFileSync(file, JSON.stringify(s, null, 2) + '\n');
```

删的顺序有讲究：先删顺序里的幽灵 id，再删表里的孤儿——顺序是主索引，两条对不上时以顺序为准。session 归属冲突时保留顺序里靠前的那个（那是先被记录下来的）。

跑之前把文件拷一份出来先试，输出应该只有 `无需修改` 或几行"删了什么"，最后一行是 `PASS`。路径不存在的实体只告警不自动删——外接盘没插的时候，自动删就是数据丢失。

## 结果

校验 5 条全过，重启后工作区列表回来了，新建工作区正常。会话没丢：它在正确的那个工作区名下，被删掉的只是冒领它的记录。

判定的顺序记一下：**先验状态文件能不能过校验，再看服务有没有注册上，最后才轮到网络和依赖。**这个报错长得像网络问题，实际上离网络最远。
