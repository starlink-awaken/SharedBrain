---
Type: Implementation
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L4
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Summary: EnhancedSessionAdapter 详细实施设计 for the role-worker collaboration enhancement project.
Tags:
- implementation
- design
- roles
- workers
- session-adapter
---

## 0. 形式化摘要 ≝

```logic
Document(RoleWorkerEnhancementSessionAdapter) :
    Define(Goal)    : 描述 EnhancedSessionAdapter 的详细实现设计
    Define(Scope)   : 会话适配、兼容层与实现细节边界
□ (Component_Design_Clear ↔ Contributors_can_implement_the_component_with_clear_design_boundaries)
Constraint: "[!!] Detailed design docs must keep component boundaries, dependencies, and assumptions explicit"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当任务涉及《EnhancedSessionAdapter 详细实施设计》对应的组件或方案时，参考本页。
>
> **使用时机**:
> 1. 需要理解该组件/方案的实现边界时
> 2. 评审该组件的实现边界和依赖时
>
> **禁止行为**:
> - 不要把详细设计退化成仅有愿景、没有实现约束的说明

# EnhancedSessionAdapter 详细实施设计

> **版本**: 1.0.0
> **状态**: 待 Review
> **目标**: EnhancedSession ↔ RoleWorkerSession 双向适配

## 1. 数据模型映射

### 1.1 字段对照表

| EnhancedSession | RoleWorkerSession | 映射规则 |
|-----------------|-------------------|----------|
| `session_id` | `session_id` | 直接映射 |
| `role_id` | `role_id` | 直接映射 |
| `worker_id` | `worker_id` | 直接映射 |
| `started_at` | `started_at` | datetime → datetime |
| `last_active` | `last_active` | datetime → datetime |
| `status` | `status` | SessionStatus enum → str |
| `working_data` | `state_snapshot` | 重命名 |
| `memory_snapshot` | `memory_context_dump` | 重命名 |
| `task_context` | - | ⚠️ 需单独处理 |
| `persistence_version` | - | ❌ 不存储 |
| `checkpoint_enabled` | - | ❌ 不存储 |
| `last_checkpoint` | - | ❌ 不存储 |
| `metadata` | - | ❌ 不存储 |

### 1.2 缺失字段处理

| 字段 | 策略 |
|------|------|
| `task_context` | 存储为 JSON 字符串 |
| `persistence_version` | 默认 1 |
| `checkpoint_enabled` | 默认 True |
| `last_checkpoint` | 默认 None |
| `metadata` | 默认空字典 |
| `ended_at` | 仅在 status=ended 时设置 |

## 2. 接口设计

```python
class EnhancedSessionAdapter:
    """EnhancedSession ↔ RoleWorkerSession 适配器"""

    # ========== 双向转换 ==========

    @staticmethod
    def to_role_worker_session(session: EnhancedSession) -> RoleWorkerSession:
        """EnhancedSession → RoleWorkerSession"""

        return RoleWorkerSession(
            session_id=session.session_id,
            role_id=session.role_id,
            worker_id=session.worker_id,
            started_at=session.started_at,
            last_active=session.last_active,
            state_snapshot=session.working_data,
            memory_context_dump=session.memory_snapshot,
            status=session.status.value,
        )

    @staticmethod
    def to_enhanced_session(
        rws: RoleWorkerSession,
        task_context: dict | None = None,
    ) -> EnhancedSession:
        """RoleWorkerSession → EnhancedSession"""

        session = EnhancedSession(
            session_id=rws.session_id,
            role_id=rws.role_id,
            worker_id=rws.worker_id,
            started_at=rws.started_at,
            last_active=rws.last_active,
            status=SessionStatus(rws.status),
            working_data=rws.state_snapshot,
            memory_snapshot=rws.memory_context_dump,
            task_context=task_context,
        )

        # 缺失字段使用默认值
        session.persistence_version = 1
        session.checkpoint_enabled = True

        return session

    # ========== 批量转换 ==========

    @staticmethod
    def to_role_worker_sessions(
        sessions: list[EnhancedSession]
    ) -> list[RoleWorkerSession]:
        """批量转换 EnhancedSession → RoleWorkerSession"""
        return [EnhancedSessionAdapter.to_role_worker_session(s) for s in sessions]

    @staticmethod
    def to_enhanced_sessions(
        rw_sessions: list[RoleWorkerSession],
    ) -> list[EnhancedSession]:
        """批量转换 RoleWorkerSession → EnhancedSession"""
        return [EnhancedSessionAdapter.to_enhanced_session(rws) for rws in rw_sessions]
```

## 3. 统一存储接口

```python
class UnifiedSessionStorage(Protocol):
    """统一会话存储接口"""

    def create(self, session: EnhancedSession) -> bool: ...
    def get(self, session_id: str) -> EnhancedSession | None: ...
    def update(self, session: EnhancedSession) -> bool: ...
    def delete(self, session_id: str) -> bool: ...
    def get_by_role(self, role_id: str) -> list[EnhancedSession]: ...
    def get_by_worker(self, worker_id: str) -> list[EnhancedSession]: ...
    def get_active_sessions(self) -> list[EnhancedSession]: ...


class SQLiteSessionStorageAdapter:
    """SQLite 存储适配器 - 实现统一接口"""

    def __init__(self, db_path: str):
        self._storage = SessionStorage(db_path)

    def create(self, session: EnhancedSession) -> bool:
        """创建会话"""
        rws = EnhancedSessionAdapter.to_role_worker_session(session)
        try:
            self._storage.create(rws)
            return True
        except Exception:
            return False

    def get(self, session_id: str) -> EnhancedSession | None:
        """获取会话"""
        rws = self._storage.get(session_id)
        if not rws:
            return None

        # 尝试获取 task_context（如果存储在其他地方）
        task_context = self._get_task_context(session_id)

        return EnhancedSessionAdapter.to_enhanced_session(rws, task_context)

    def update(self, session: EnhancedSession) -> bool:
        """更新会话"""
        rws = EnhancedSessionAdapter.to_role_worker_session(session)
        return self._storage.update(rws)

    def delete(self, session_id: str) -> bool:
        """删除会话"""
        return self._storage.delete(session_id)

    def get_by_role(self, role_id: str) -> list[EnhancedSession]:
        """按角色获取"""
        sessions = self._storage.list_sessions(role_id=role_id)
        return EnhancedSessionAdapter.to_enhanced_sessions(sessions)

    def get_by_worker(self, worker_id: str) -> list[EnhancedSession]:
        """按 Worker 获取"""
        sessions = self._storage.list_sessions(worker_id=worker_id)
        return EnhancedSessionAdapter.to_enhanced_sessions(sessions)

    def get_active_sessions(self) -> list[EnhancedSession]:
        """获取活跃会话"""
        sessions = self._storage.list_sessions(status="active")
        return EnhancedSessionAdapter.to_enhanced_sessions(sessions)

    def _get_task_context(self, session_id: str) -> dict | None:
        """获取任务上下文（可选扩展）"""
        # 预留接口，可扩展存储 task_context
        return None
```

## 4. 实现步骤

### Step 1: 创建适配器类

**文件**: `organs/D-Memory/organs/session_adapter.py`

```python
""""""

import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Protocol

# ... imports and class definitions
```

### Step 2: 实现转换方法

- `to_role_worker_session()` - 单向转换
- `to_enhanced_session()` - 单向转换
- 批量转换方法

### Step 3: 实现统一存储

- `SQLiteSessionStorageAdapter` 类
- 实现 `UnifiedSessionStorage` 接口

### Step 4: 单元测试

| 测试项 | 验证 |
|--------|------|
| T1 | to_role_worker_session 字段正确 |
| T2 | to_enhanced_session 字段正确 |
| T3 | 状态枚举转换正确 |
| T4 | SQLite 存储 CRUD 正确 |
| T5 | 批量转换正确 |
| T6 | 异常处理正确 |

## 5. 验收标准

| ID | 测试项 | 验收条件 |
|----|--------|----------|
| T1 | 字段映射 | 所有公共字段正确映射 |
| T2 | 状态转换 | SessionStatus ↔ str 正确 |
| T3 | CRUD 操作 | 增删改查功能正常 |
| T4 | 批量操作 | 批量转换正确 |
| T5 | 向后兼容 | 旧数据可正常加载 |

## 6. Review 要点

### @Architect
- [ ] 数据模型映射是否完整
- [ ] 接口设计是否符合规范
- [ ] 是否支持扩展

### @未来Devil
- [ ] 异常处理是否充分
- [ ] 性能开销是否可接受
- [ ] 边界条件是否处理

### @Sage
- [ ] 批量操作性能
- [ ] 内存占用

### @Keeper
- [ ] 类型安全
- [ ] 数据完整性
