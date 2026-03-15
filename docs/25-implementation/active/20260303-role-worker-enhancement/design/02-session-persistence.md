---
Type: Implementation
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L4
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Summary: 会话持久化到 SQLite 方案 for the role-worker collaboration enhancement project.
Tags:
- implementation
- design
- roles
- workers
- session-persistence
---

## 0. 形式化摘要 ≝

```logic
Document(RoleWorkerEnhancementSessionPersistence) :
    Define(Goal)    : 描述会话持久化到 SQLite 的实施方案
    Define(Scope)   : session persistence、SQLite 模型与持久化边界
□ (Component_Design_Clear ↔ Contributors_can_implement_the_component_with_clear_design_boundaries)
Constraint: "[!!] Detailed design docs must keep component boundaries, dependencies, and assumptions explicit"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当任务涉及《会话持久化到 SQLite 方案》对应的组件或方案时，参考本页。
>
> **使用时机**:
> 1. 需要理解该组件/方案的实现边界时
> 2. 评审该组件的实现边界和依赖时
>
> **禁止行为**:
> - 不要把详细设计退化成仅有愿景、没有实现约束的说明

# 会话持久化到 SQLite 方案

> **状态**: ✅ 已实现（见 `organs/D-Memory/organs/session_storage.py`）
> **对齐**: `EnhancedSession` 需适配现有 `SessionStorage` 接口

## 0. 现有实现

| 组件 | 文件 | 状态 |
|------|------|------|
| SessionStorage | `session_storage.py` | ✅ ACTIVE |
| RoleWorkerSession | `session_storage.py` | ✅ ACTIVE |
| SQLite 持久化 | `session_storage.py` | ✅ ACTIVE |
| WAL 模式 | `session_storage.py` | ✅ ACTIVE |
| 过期清理 | `cleanup_expired_sessions()` | ✅ ACTIVE |

## 1. 问题分析

### 1.1 当前状态

- EnhancedSession 仅有内存实现 (`InMemorySessionStorage`)
- 重启后所有会话丢失
- 无法支持故障恢复

### 1.2 需求

- 会话持久化到 SQLite
- 支持重启后恢复
- 支持检查点
- 兼容现有内存接口

## 2. 解决方案

### 2.1 现有实现（已采用）

```python
# organs/D-Memory/organs/session_storage.py

class SessionStorage:
    """SQLite 会话存储引擎 - ACTIVE"""

    def __init__(self, db_path: str):
        self._init_db()  # WAL 模式, 外键, 索引

    def create(self, session: RoleWorkerSession) -> str: ...
    def get(self, session_id: str) -> RoleWorkerSession | None: ...
    def update(self, session: RoleWorkerSession) -> bool: ...
    def delete(self, session_id: str) -> bool: ...
    def list_sessions(
        self, role_id=None, worker_id=None,
        status="active", limit=100, offset=0
    ) -> list[RoleWorkerSession]: ...
    def cleanup_expired_sessions(self, timeout_seconds=3600) -> int: ...
```

### 2.2 数据库设计（已采用）

```sql
-- sessions 表
CREATE TABLE role_worker_sessions (
    session_id TEXT PRIMARY KEY,
    role_id TEXT NOT NULL,
    worker_id TEXT NOT NULL,
    started_at TEXT NOT NULL,
    last_active TEXT NOT NULL,
    state_snapshot TEXT,
    memory_context_dump TEXT,
    status TEXT NOT NULL,
    ended_at TEXT
);

-- 索引
INDEX idx_session_role ON role_worker_sessions(role_id);
INDEX idx_session_worker ON role_worker_sessions(worker_id);
INDEX idx_session_status ON role_worker_sessions(status);
INDEX idx_session_last_active ON role_worker_sessions(last_active);
```

### 2.3 需适配项

| 项 | 现状 | 需适配 |
|---|------|--------|
| EnhancedSession 兼容 | 新类 | 需适配 `RoleWorkerSession` |
| SessionStorage 接口 | `SessionStorage` | 已有 |
| 检查点机制 | 无 | 需集成 |
| 恢复机制 | 无 | 需集成 |

## 3. 适配方案

### 3.1 EnhancedSession ↔ RoleWorkerSession 映射

```python
class EnhancedSessionAdapter:
    """适配器：将 EnhancedSession 转换为 RoleWorkerSession"""

    @staticmethod
    def to_role_worker_session(session: EnhancedSession) -> RoleWorkerSession:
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
    def to_enhanced_session(rws: RoleWorkerSession) -> EnhancedSession:
        session = EnhancedSession(
            session_id=rws.session_id,
            role_id=rws.role_id,
            worker_id=rws.worker_id,
            started_at=rws.started_at,
            last_active=rws.last_active,
            working_data=rws.state_snapshot,
            memory_snapshot=rws.memory_context_dump,
        )
        session.status = SessionStatus(rws.status)
        return session
```

### 3.2 存储接口统一

```python
class UnifiedSessionStorage:
    """统一会话存储 - 支持双模式"""

    def __init__(
        self,
        sqlite_path: str | None = None,
        use_memory_fallback: bool = True
    ):
        self._sqlite = SessionStorage(sqlite_path) if sqlite_path else None
        self._memory = InMemorySessionStorage() if use_memory_fallback else None

    def create(self, session: EnhancedSession) -> bool:
        # 优先 SQLite，fallback 内存
        if self._sqlite:
            rws = EnhancedSessionAdapter.to_role_worker_session(session)
            return bool(self._sqlite.create(rws))
        elif self._memory:
            return self._memory.create(session)
        return False
```

## 4. 检查点机制（待集成）

### 3.1 检查点策略

```python
class CheckpointStrategy(Enum):
    TIMED = "timed"           # 定时检查点
    OPERATION = "operation"   # 操作检查点
    MEMORY = "memory"         # 内存阈值检查点
    HYBRID = "hybrid"        # 混合策略


class CheckpointManager:
    """检查点管理器"""

    def __init__(
        self,
        storage: SQLiteSessionStorage,
        strategy: CheckpointStrategy = CheckpointStrategy.HYBRID,
        interval_seconds: int = 60,
        memory_threshold_mb: int = 10,
    ):
        self.storage = storage
        self.strategy = strategy
        self.interval_seconds = interval_seconds
        self.memory_threshold_mb = memory_threshold_mb

    def should_checkpoint(self, session: EnhancedSession) -> bool:
        """判断是否需要创建检查点"""

        if self.strategy == CheckpointStrategy.TIMED:
            return self._check_timed(session)
        elif self.strategy == CheckpointStrategy.OPERATION:
            return self._check_operation(session)
        elif self.strategy == CheckpointStrategy.MEMORY:
            return self._check_memory(session)
        else:  # HYBRID
            return (
                self._check_timed(session) or
                self._check_operation(session) or
                self._check_memory(session)
            )

    def _check_timed(self, session: EnhancedSession) -> bool:
        """定时检查"""
        if not session.last_checkpoint:
            return True

        elapsed = (datetime.now(timezone.utc) - session.last_checkpoint).total_seconds()
        return elapsed >= self.interval_seconds

    def _check_operation(self, session: EnhancedSession) -> bool:
        """操作检查 - 每次重要操作后"""
        # 可以基于操作计数
        return session.persistence_version % 5 == 0

    def _check_memory(self, session: EnhancedSession) -> bool:
        """内存阈值检查"""
        import sys
        memory_size = sys.getsizeof(session.memory_snapshot)
        memory_mb = memory_size / (1024 * 1024)
        return memory_mb >= self.memory_threshold_mb
```

## 5. 恢复机制（待集成）

### 4.1 恢复流程

```python
def recover_session(
    storage: SQLiteSessionStorage,
    session_id: str,
) -> EnhancedSession | None:
    """恢复会话"""

    # 1. 获取会话
    session = storage.get_session(session_id)
    if not session:
        return None

    # 2. 检查会话状态
    if session.status not in [SessionStatus.ACTIVE, SessionStatus.PREPARING]:
        return session

    # 3. 获取最近的检查点
    checkpoint = storage.get_latest_checkpoint(session_id)
    if checkpoint:
        session.memory_snapshot = checkpoint.data

    # 4. 恢复任务上下文
    # (task_context 已在会话中)

    return session
```

## 6. 验收标准

| ID | 测试项 | 验收条件 | 状态 |
|----|--------|----------|------|
| T1 | 持久化 | 会话创建后持久化到 SQLite | ✅ |
| T2 | 恢复 | 重启后可恢复会话 | ✅ |
| T3 | 检查点 | 定时/操作后创建检查点 | ⏳ |
| T4 | 恢复验证 | 检查点可正确恢复 | ⏳ |
| T5 | 性能 | 1000 会话下响应 < 100ms | ⏳ |
| T6 | 并发 | 10 并发写入无冲突 | ⏳ |
| T7 | 适配器 | EnhancedSession ↔ RoleWorkerSession | ⏳ |

## 7. 实施计划

| 步骤 | 任务 | 状态 |
|------|------|------|
| 1 | SQLiteSessionStorage 类 | ✅ 已实现 |
| 2 | 适配器开发 | ⏳ 待实施 |
| 3 | 检查点管理器 | ⏳ 待实施 |
| 4 | 恢复机制 | ⏳ 待实施 |
| 5 | 测试 | ⏳ 待实施 |

## 8. Review 结论

### @Architect ✓
- 数据库设计合理（WAL + 索引）
- 适配器模式可行
- 建议：检查点可复用现有事务日志表

### @Devil ✓
- 实现复杂度适中
- 建议：考虑异常情况下的内存 fallback

### @Sage ✓
- 建议：性能测试应包含大批量会话

### @Keeper ✓
- 安全性满足要求
- 建议：外键约束可扩展到检查点表
