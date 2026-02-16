---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 04-governance/INDEX.md
Updated: '2026-02-14'
Created: 2026-02-15
Layer: L2
Constraint: STRICT
Type: Knowledge
---
## 0. 形式化摘要 ≝

```
Chive ≝ { ... }
```





---


# 🐝 Hive 通信协议 (Hive Communication Protocol) — L2 治理层


---

## 形式化摘要 ≝

```
HiveProtocol : Protocol
内涵  ≝ {Channel, Message, Obligation, Propagation, Lifecycle}
外延  ≝ {h | h ∈ L2 ∧ governs(h, Communication)}
公理  ≝
    (H1) Hive ≝ {Bulletin, Inbox, Archive}
    (H2) ∀m ∈ Message: traceable(m) ∧ actionable(m)
    (H3) ∀a ∈ Agent: reads(a, Hive) ∧ writes(a, Hive)
    (H4) □(information_flow ∧ state_synchronization)
    (H5) evolves(HiveProtocol) ∧ ¬(HiveProtocol == fixed_endpoint) [per MV-1]
    (H6) has_metric(HiveProtocol) ∧ has_standard(HiveProtocol)     [per MV-2]
    (H7) bounded_by(L0) ∧ ¬violates_ethics(HiveProtocol)           [per MV-3]
前置  ⊣ {L0: GovernanceLaw, L1: Vision, Meta-Vision (L-2)}
衍化  ⊢ {L3: Context, L4: Execution}
约束  ⚠️ REQUIRED — 所有通信必须遵循此协议
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须执行
>
> Hive 协议是系统神经系统，确保信息在无状态 Agent 间有效流转。

---

## 1. 协议目标

1.  **信息同步**: 解决 Agent 间的信息孤岛。
2.  **状态一致**: 确保系统状态在分布式环境中保持一致。
3.  **流程闭环**: 确保任务和 RFC 有始有终。

---

## 2. 通信频道 (Channels)

### 2.1 双频道架构

| 频道         | 文件                     | 类型         | 用途                      |
| :----------- | :----------------------- | :----------- | :------------------------ |
| **Bulletin** | `Hive/Bulletin.md`       | 广播 (1:N)   | 全局通知，所有 Agent 必读 |
| **Inbox**    | `Hive/Inbox/{RoleID}.md` | 点对点 (1:1) | 定向通知，仅目标角色读取  |

### 2.2 频道选择

- **全局事件** (如标准发布、RFC 状态) → **Bulletin**
- **定向任务** (如任务分配、审议请求) → **Inbox**
- **混合场景** (如阻塞通知) → **Inbox (上游) + Bulletin (全局)**

---

## 3. 消息类型 (Message Types)

| 类型     | 代码                 | 频道     | 触发条件       |
| :------- | :------------------- | :------- | :------------- |
| 任务完成 | `TASK_COMPLETED`     | Bulletin | DELIVERY 提交  |
| 任务分配 | `TASK_ASSIGNED`      | Inbox    | 任务分派       |
| RFC 提交 | `RFC_SUBMITTED`      | Bulletin | RFC 进入 DRAFT |
| 审议请求 | `RFC_REVIEW_REQUEST` | Inbox    | 需要审议       |
| 状态变更 | `RFC_STATUS`         | Bulletin | RFC 状态变化   |
| 标准发布 | `STANDARD_PUBLISHED` | Bulletin | 新标准生效     |
| 变更传播 | `CHANGE_PROPAGATION` | Inbox    | 上游变更通知   |
| 会话开始 | `SESSION_START`      | Bulletin | Agent 上线     |
| 会话结束 | `SESSION_END`        | Bulletin | Agent 下线     |

---

## 4. 读写义务 (Obligations)

### 4.1 写入义务

- **及时性**: 事件发生后立即写入。
- **完整性**: 包含所有必填字段 (ID, Time, Sender, Content)。
- **规范性**: 遵循消息模板。

### 4.2 读取义务

- **冷启动**: 必须读取 Bulletin (PENDING) 和 Inbox (UNREAD)。
- **响应**: 对 UNREAD 消息必须做出响应 (ACK/ACTION)。

---

## 5. 归档机制 (Archival)

- **滚动归档**: Bulletin > 1500 行时归档至 `Hive/Archive/Daily/`。
- **Sprint 归档**: Sprint 结束时归档至 `Hive/Archive/Sprint/`。

---

*Last Updated: 2026-02-14 by @Worker-Claude*
