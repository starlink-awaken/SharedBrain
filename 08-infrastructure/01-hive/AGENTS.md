---
Status: 'ACTIVE'
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: '08-infrastructure/INDEX.md'
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: 'L4'
Constraint: 'REQUIRED'
Type: '[INFO | ACTION | DECISION]'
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



# HIVE COMMUNICATION SYSTEM

Agent通信系统。公告板(Bulletin)和收件箱(Inbox)。

---

## STRUCTURE

```
Hive/
├── Bulletin.md     ← 全局公告板 (PENDING消息必查)
└── Inbox/          ← Agent私信 (21 files)
```

---

## WHERE TO LOOK

| 任务 | 位置 | 说明 |
|:---|:---|:---|
| **查待办消息** | Bulletin.md (status: PENDING) | 冷启动必查 |
| **查私信** | Inbox/@YourRole_*.md | 定向消息 |
| **发公告** | 手动追加到 Bulletin.md | 遵循格式 |

---

## CONVENTIONS

### Bulletin 格式

```markdown
## [YYYY-MM-DD HH:MM] @Sender → @Receiver(s)

Message content...
```

### Inbox 私信

- **命名**: `@Receiver_YYYYMMDD_topic.md`
- **用途**: 长消息、复杂协作

---

## ANTI-PATTERNS

| 禁止 | 原因 |
|:---|:---|
| 删除 Bulletin 消息 | 通信记录保留 |
| 跳过 PENDING 检查 | 漏掉重要任务 |
| 私自修改他人消息 | 通信完整性 |
