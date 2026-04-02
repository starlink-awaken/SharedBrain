---
Type: DomainNavigator
Layer: L1
Domain: D-Continuity
Status: ACTIVE
Updated: 2026-03-27
Authority: 3
Compiled-From: []
Keywords: [continuity, session, sync, migration, conflict, state]
---

# 🔄 D-Continuity — Continuity & Session Management Domain

## ⚡ 快查

- 会话存储 → `session/session_store.py`
- 会话同步 → `session/session_sync.py`
- 上下文迁移 → `continuity/context_migration.py`
- 冲突解决 → `continuity/conflict_resolution.py`
- 状态管理 → `state/atomic_state_manager.py`

## 🗺️ 位置与职责

> `D-Continuity/` 负责 HIVE-CONTINUUM 中的连续性平面，管理会话生命周期、状态同步、冲突解决和上下文迁移。

从 `D-Execution` 拆分而来（Phase 2, 2026-03-27）。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `session/` | 会话管理 | 会话存储、同步、队列 |
| `continuity/` | 连续性逻辑 | 迁移、冲突、交接 |
| `state/` | 状态管理 | 原子状态、状态机 |

## 🔗 依赖关系

- **依赖于**: `nucleus/`, `organs/D-Memory/`, `organs/D-Execution/`
- **被依赖于**: `organs/D-Voice/`, `organs/D-Gateway/`

## ✅ 验证

```bash
python3 -m pytest tests/unit/organs/D-Continuity/ -q
```
