---
Type: Implementation
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L4
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Summary: CheckpointManager 详细实施设计 for the role-worker collaboration enhancement project.
Tags:
- implementation
- design
- roles
- workers
- checkpoint-manager
---

## 0. 形式化摘要 ≝

```logic
Document(RoleWorkerEnhancementCheckpointManager) :
    Define(Goal)    : 描述 CheckpointManager 的详细实施设计
    Define(Scope)   : checkpoint 管理、状态快照与恢复边界
□ (Component_Design_Clear ↔ Contributors_can_implement_the_component_with_clear_design_boundaries)
Constraint: "[!!] Detailed design docs must keep component boundaries, dependencies, and assumptions explicit"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当任务涉及《CheckpointManager 详细实施设计》对应的组件或方案时，参考本页。
>
> **使用时机**:
> 1. 需要理解该组件/方案的实现边界时
> 2. 评审该组件的实现边界和依赖时
>
> **禁止行为**:
> - 不要把详细设计退化成仅有愿景、没有实现约束的说明

# CheckpointManager 详细实施设计

> **版本**: 1.0.0
> **状态**: 待 Review
> **目标**: 会话检查点管理

## 1. 问题分析

### 1.1 现状

- EnhancedSession 有 `create_checkpoint()` 方法
- 缺少独立检查点存储
- 缺少检查点恢复机制

### 1.2 需求

- 检查点持久化存储
- 多版本检查点支持
- 自动/手动创建检查点
- 恢复机制

## 2. 架构设计

### 2.1 组件结构

```
CheckpointManager
├── CheckpointPolicy (策略)
│   ├── TimedPolicy      # 定时检查点
│   ├── OperationPolicy  # 操作计数检查点
│   ├── MemoryPolicy     # 内存阈值检查点
│   └── HybridPolicy     # 混合策略
├── CheckpointStorage    # 检查点存储
│   └── SQLiteCheckpoints
└── RecoveryManager      # 恢复管理
```

### 2.2 数据模型

```python
@dataclass
class SessionCheckpoint:
    """会话检查点"""
    checkpoint_id: str
    session_id: str
    version: int

    # 快照数据
    working_data: dict
    memory_snapshot: dict
    task_context: dict | None

    # 元数据
    created_at: datetime
    size_bytes: int
    description: str = ""
```

### 2.3 接口设计

```python
class CheckpointPolicy(Protocol):
    """检查点策略接口"""

    def should_create_checkpoint(
        self,
        session: EnhancedSession
    ) -> bool: ...

    def get_priority(
        self,
        session: EnhancedSession
    ) -> int: ...


class CheckpointManager:
    """会话检查点管理器"""

    def __init__(
        self,
        storage: "CheckpointStorage",
        policy: CheckpointPolicy | None = None,
        max_checkpoints: int = 10,
    ):
        self.storage = storage
        self.policy = policy or HybridPolicy()
        self.max_checkpoints = max_checkpoints

    def maybe_create_checkpoint(
        self,
        session: EnhancedSession,
        force: bool = False,
    ) -> SessionCheckpoint | None:
        """可能创建检查点"""

        if not force and not self.policy.should_create_checkpoint(session):
            return None

        checkpoint = self._create_checkpoint(session)

        # 清理旧检查点
        self._cleanup_old_checkpoints(session.session_id)

        return checkpoint

    def _create_checkpoint(
        self,
        session: EnhancedSession,
    ) -> SessionCheckpoint:
        """创建检查点"""

        checkpoint = SessionCheckpoint(
            checkpoint_id=str(uuid.uuid4()),
            session_id=session.session_id,
            version=session.persistence_version,
            working_data=copy.deepcopy(session.working_data),
            memory_snapshot=copy.deepcopy(session.memory_snapshot),
            task_context=session.task_context,
            created_at=datetime.now(timezone.utc),
            size_bytes=sys.getsizeof(session.working_data) +
                       sys.getsizeof(session.memory_snapshot),
        )

        self.storage.save(checkpoint)

        # 更新会话
        session.last_checkpoint = checkpoint.created_at
        session.persistence_version += 1

        return checkpoint

    def restore_checkpoint(
        self,
        session_id: str,
        checkpoint_id: str | None = None,
    ) -> dict | None:
        """恢复检查点"""

        if checkpoint_id:
            checkpoint = self.storage.get(checkpoint_id)
        else:
            checkpoint = self.storage.get_latest(session_id)

        if not checkpoint:
            return None

        return {
            "working_data": checkpoint.working_data,
            "memory_snapshot": checkpoint.memory_snapshot,
            "task_context": checkpoint.task_context,
            "restored_at": datetime.now(timezone.utc),
        }

    def _cleanup_old_checkpoints(self, session_id: str):
        """清理旧检查点"""

        checkpoints = self.storage.list(session_id)

        if len(checkpoints) > self.max_checkpoints:
            to_delete = checkpoints[self.max_checkpoints:]
            for cp in to_delete:
                self.storage.delete(cp.checkpoint_id)
```

## 3. 检查点策略实现

```python
class TimedPolicy:
    """定时检查点策略"""

    def __init__(self, interval_seconds: int = 60):
        self.interval = interval_seconds

    def should_create_checkpoint(self, session: EnhancedSession) -> bool:
        if not session.last_checkpoint:
            return True

        elapsed = (datetime.now(timezone.utc) - session.last_checkpoint).total_seconds()
        return elapsed >= self.interval


class OperationPolicy:
    """操作计数检查点策略"""

    def __init__(self, interval: int = 10):
        self.interval = interval

    def should_create_checkpoint(self, session: EnhancedSession) -> bool:
        return session.persistence_version % self.interval == 0


class MemoryPolicy:
    """内存阈值检查点策略"""

    def __init__(self, threshold_mb: float = 10.0):
        self.threshold_bytes = threshold_mb * 1024 * 1024

    def should_create_checkpoint(self, session: EnhancedSession) -> bool:
        import sys
        size = sys.getsizeof(session.working_data) + sys.getsizeof(session.memory_snapshot)
        return size >= self.threshold_bytes


class HybridPolicy:
    """混合检查点策略 - 默认"""

    def __init__(
        self,
        interval_seconds: int = 60,
        operation_interval: int = 10,
        memory_threshold_mb: float = 10.0,
    ):
        self.timed = TimedPolicy(interval_seconds)
        self.operation = OperationPolicy(operation_interval)
        self.memory = MemoryPolicy(memory_threshold_mb)

    def should_create_checkpoint(self, session: EnhancedSession) -> bool:
        return (
            self.timed.should_create_checkpoint(session) or
            self.operation.should_create_checkpoint(session) or
            self.memory.should_create_checkpoint(session)
        )
```

## 4. 检查点存储

```python
class CheckpointStorage(Protocol):
    """检查点存储接口"""

    def save(self, checkpoint: SessionCheckpoint) -> bool: ...
    def get(self, checkpoint_id: str) -> SessionCheckpoint | None: ...
    def get_latest(self, session_id: str) -> SessionCheckpoint | None: ...
    def list(self, session_id: str) -> list[SessionCheckpoint]: ...
    def delete(self, checkpoint_id: str) -> bool: ...


class SQLiteCheckpointStorage:
    """SQLite 检查点存储"""

    def __init__(self, db_path: str):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        """初始化数据库"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("PRAGMA journal_mode=WAL")
            conn.execute("""
                CREATE TABLE IF NOT EXISTS session_checkpoints (
                    checkpoint_id TEXT PRIMARY KEY,
                    session_id TEXT NOT NULL,
                    version INTEGER NOT NULL,
                    working_data TEXT,
                    memory_snapshot TEXT,
                    task_context TEXT,
                    created_at TEXT NOT NULL,
                    size_bytes INTEGER,
                    description TEXT,

                    INDEX idx_session_id (session_id),
                    INDEX idx_created_at (created_at)
                )
            """)

    def save(self, checkpoint: SessionCheckpoint) -> bool:
        """保存检查点"""
        import json

        with self._get_conn() as conn:
            conn.execute("""
                INSERT INTO session_checkpoints (
                    checkpoint_id, session_id, version, working_data,
                    memory_snapshot, task_context, created_at, size_bytes, description
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                checkpoint.checkpoint_id,
                checkpoint.session_id,
                checkpoint.version,
                json.dumps(checkpoint.working_data),
                json.dumps(checkpoint.memory_snapshot),
                json.dumps(checkpoint.task_context) if checkpoint.task_context else None,
                checkpoint.created_at.isoformat(),
                checkpoint.size_bytes,
                checkpoint.description,
            ))
            conn.commit()
        return True

    def get(self, checkpoint_id: str) -> SessionCheckpoint | None:
        """获取检查点"""
        # ... 实现
        pass

    def get_latest(self, session_id: str) -> SessionCheckpoint | None:
        """获取最新检查点"""
        # ... 实现
        pass

    def list(self, session_id: str) -> list[SessionCheckpoint]:
        """列出检查点"""
        # ... 实现
        pass

    def delete(self, checkpoint_id: str) -> bool:
        """删除检查点"""
        # ... 实现
        pass
```

## 5. 实现步骤

### Step 1: 创建数据模型

**文件**: `organs/D-Memory/organs/checkpoint_manager.py`

- `SessionCheckpoint` 数据类
- `CheckpointPolicy` 接口
- 各种策略实现

### Step 2: 实现 CheckpointManager

- `maybe_create_checkpoint()`
- `_create_checkpoint()`
- `restore_checkpoint()`
- `_cleanup_old_checkpoints()`

### Step 3: 实现 SQLiteCheckpointStorage

- 表创建
- CRUD 操作
- 查询优化

### Step 4: 单元测试

| 测试项 | 验证 |
|--------|------|
| T1 | 策略判断正确 |
| T2 | 检查点创建 |
| T3 | 检查点恢复 |
| T4 | 旧检查点清理 |
| T5 | 并发安全 |

## 6. 验收标准

| ID | 测试项 | 验收条件 |
|----|--------|----------|
| T1 | 定时策略 | 间隔触发 |
| T2 | 操作策略 | N 次操作触发 |
| T3 | 内存策略 | 阈值触发 |
| T4 | 恢复 | 正确恢复数据 |
| T5 | 清理 | 超过上限删除旧 |
| T6 | 性能 | 100 检查点 < 1s |

## 7. Review 要点

### @Architect
- [ ] 架构是否符合系统设计
- [ ] 是否与现有组件冲突

### @Devil
- [ ] 异常处理
- [ ] 并发安全

### @Sage
- [ ] 性能测试
- [ ] 存储优化

### @Keeper
- [ ] 数据完整性
- [ ] 备份恢复
