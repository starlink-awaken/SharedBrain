---
Type: Organ Documentation
Status: Active
Version: 1.0.0
Owner: '@Prime'
Layer: D-Continuity
Constraint: Must guarantee no data loss during cross-domain handover
Summary: '连续性器官 - 负责 Agent 交接、上下文迁移与会话同步'
Tags:
- continuity
- handover
- session
Authority: organs/D-Continuity/AGENTS.md
---

# D-Continuity - 连续性域

**版本**: 1.0.0
**状态**: Active
**作者**: @Copilot
**日期**: 2026-04-20

---

## 概述

D-Continuity 管理跨 Agent 边界的无缝交接与上下文保持。当任务在不同 Agent 或域之间转移时，
TransferOrchestrator 协调完整的握手流程，确保上下文、状态和元数据零丢失迁移。

冲突解决采用确定性角色权威评分机制（ConflictResolver），结合原子状态管理（AtomicStateManager）
保证 ACID 级别的状态转换。所有交接操作通过不可变审计日志（HandoverLog）记录，
会话状态持久化于 SQLite，支持跨实例同步。

## 核心组件

| 组件 | 路径 | 说明 |
|------|------|------|
| TransferOrchestrator | `continuity/transfer_orchestrator.py` | Agent 交接编排 |
| ConflictResolver | `continuity/conflict_resolver.py` | 确定性冲突回退解决 |
| ContextMigration | `continuity/context_migration.py` | 跨域上下文迁移 |
| HandoverLog | `continuity/handover_log.py` | 不可变审计日志 |
| SessionStore | `session/session_store.py` | SQLite 持久会话存储 |
| SessionSync | `session/session_sync.py` | 会话同步协议 |
| AtomicStateManager | `state/atomic_state_manager.py` | ACID 状态转换管理 |

## BOS-URI 接口

```
bos://D-Continuity/transfer/initiate    — 发起 Agent 交接
bos://D-Continuity/transfer/complete     — 完成交接确认
bos://D-Continuity/context/migrate       — 跨域上下文迁移
bos://D-Continuity/session/sync          — 会话同步
bos://D-Continuity/session/restore       — 会话恢复
bos://D-Continuity/conflict/resolve      — 冲突解决
bos://D-Continuity/audit/query           — 审计日志查询
```

## 架构约束

- 交接操作必须原子完成，不允许部分状态迁移
- ConflictResolver 必须保证确定性输出（相同输入 → 相同结果）
- HandoverLog 为只追加模式，已写入记录不可修改或删除
- 会话状态使用 WAL 模式 SQLite，保证并发读写安全
- 跨域调用必须通过 `bos://` URI，禁止直接模块导入

## 依赖关系

- **被依赖**: D-Execution（任务交接）、D-Governance（审批流转）、D-Memory（上下文持久化）
- **依赖于**: Z-Microkernel（事件总线与路由）、D-Immunity（审计完整性校验）
