---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 08-infrastructure/INDEX.md
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: L4
Constraint: REQUIRED
Protocol: '`04-governance/03-protocols/C-Hive.md` v1.0'
Type: Knowledge
---
## 0. 形式化摘要 ≝

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。



# 🐝 Hive — 多 Agent 通信中枢


---

## 概述

Hive 是 SharedBrain 的 Agent 间通信基础设施，基于文件系统实现异步消息总线。

## 目录结构

```
Hive/
├── README.md          ← 本文件
├── Bulletin.md        ← 全局公告板 (广播频道)
├── Inbox/             ← 角色收件箱 (点对点频道)
│   └── {RoleID}.md    ← 按需创建
├── Archive/           ← 归档 (按 Sprint)
└── Messages/          ← 遗留目录，不再使用
```

## 核心机制

| 机制 | 说明 | 协议章节 |
|:---|:---|:---|
| 公告板 + 收件箱 | 双频道通信 (广播 + 点对点) | C-Hive §1 |
| 影响传播 | 上游变更级联通知下游依赖方 | C-Hive §4 |
| RFC 流转 | RFC 审议分配、反馈归集、状态通知 | C-Hive §5 |

## Agent 义务

- **冷启动时**: 读 `Bulletin.md` + 读自己的 `Inbox/{RoleID}.md`
- **任务完成时**: 写 `Bulletin.md` (TASK_COMPLETED)
- **文档变更时**: 向依赖方 Inbox 发送 CHANGE_PROPAGATION

详见 `04-governance/03-protocols/C-Hive.md`。

---

*索引义务：Hive 机制变更时必须更新本文件。*
