---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for 03-memory-push-service.md'
Tags:
- auto-metadata
Authority: docs/AGENTS.md
---

## 0. 形式化摘要 ≝

```logic
Document(Name) :
    Define(Goal)    : [待补充 - 一句话描述文档目标]
    Define(Scope)   : [待补充 - 适用范围]
□ (Success_Criteria)
Constraint: "[!!]" (关键约束)
```

## 🤖 AI Semantic Context

> **AI 指引**: [待补充 - AI 应如何理解和使用此文档]
>
> **使用时机**:
> 1. [场景 1 - 待补充]
> 2. [场景 2 - 待补充]
>
> **禁止行为**:
> - [禁止事项 1 - 待补充]



# MemoryPushService 方案

> **状态**: 待设计
> **目标**: 内存变化实时推送机制

## 1. 问题分析

### 1.1 现状

- EnhancedSession 的 memory_snapshot 存储在内存中
- 内存变化不会自动持久化
- 需要手动调用持久化方法

### 1.2 需求

- 监听内存变化（working_memory, episodic_memory 等）
- 自动/手动触发持久化推送
- 支持批量推送减少 IO
- 支持推送优先级

## 2. 架构设计

### 2.1 组件结构

```
MemoryPushService
├── PushStrategy (策略模式)
│   ├── ImmediateStrategy   # 立即推送
│   ├── DeferredStrategy   # 延迟推送
│   └── BatchStrategy      # 批量推送
├── MemoryWatcher          # 内存变化监听
├── PushQueue              # 推送队列
└── PersistenceAdapter     # 持久化适配器
```

### 2.2 接口设计

```python
class PushStrategy(Protocol):
    """推送策略接口"""

    def should_push(self, changes: list[MemoryChange]) -> bool: ...
    def get_priority(self, change: MemoryChange) -> int: ...


class MemoryChange:
    """内存变化"""
    session_id: str
    change_type: ChangeType  # ADD, UPDATE, DELETE
    memory_type: MemoryType  # WORKING, EPISODIC, SEMANTIC, RELATIONSHIP
    key: str
    value: Any
    timestamp: datetime
    priority: int = 0


class MemoryPushService:
    """内存推送服务"""

    def __init__(
        self,
        storage: SessionStorage,
        strategy: PushStrategy | None = None,
        batch_size: int = 10,
        flush_interval: float = 5.0,
    ):
        self.storage = storage
        self.strategy = strategy or BatchStrategy()
        self.batch_size = batch_size
        self.flush_interval = flush_interval
        self._queue: list[MemoryChange] = []
        self._running = False

    def start(self):
        """启动推送服务"""
        self._running = True
        # 启动后台刷新线程

    def stop(self):
        """停止推送服务"""
        self._running = False
        self.flush()  # 确保剩余数据推送

    def push(self, change: MemoryChange):
        """推送单条变化"""
        if self.strategy.should_push([change]):
            self._immediate_push([change])
        else:
            self._queue.append(change)
            self._maybe_flush()

    def push_batch(self, changes: list[MemoryChange]):
        """批量推送"""
        self._queue.extend(changes)
        self._maybe_flush()

    def flush(self):
        """强制刷新队列"""
        if self._queue:
            self._immediate_push(self._queue)
            self._queue.clear()

    def _maybe_flush(self):
        """检查是否需要刷新"""
        if len(self._queue) >= self.batch_size:
            self.flush()
```

### 2.3 推送策略实现

```python
class ImmediateStrategy:
    """立即推送策略"""

    def should_push(self, changes: list[MemoryChange]) -> bool:
        return True

    def get_priority(self, change: MemoryChange) -> int:
        return change.priority


class DeferredStrategy:
    """延迟推送策略 - 等待批量或定时"""

    def __init__(self, max_delay: float = 5.0):
        self.max_delay = max_delay

    def should_push(self, changes: list[MemoryChange]) -> bool:
        return len(changes) >= 10  # 累积 10 条再推送


class BatchStrategy:
    """批量推送策略 - 默认"""

    def __init__(self, batch_size: int = 10, interval: float = 5.0):
        self.batch_size = batch_size
        self.interval = interval

    def should_push(self, changes: list[MemoryChange]) -> bool:
        return len(changes) >= self.batch_size
```

### 2.4 与 Session 集成

```python
class EnhancedSession:
    """增强会话 - 带推送支持"""

    def __init__(self, push_service: MemoryPushService | None = None):
        self.push_service = push_service
        self.memory_snapshot: dict = {}

    def update_working_memory(self, key: str, value: Any):
        """更新工作记忆 - 自动推送"""
        self.memory_snapshot["working_memory"][key] = value

        if self.push_service:
            self.push_service.push(MemoryChange(
                session_id=self.session_id,
                change_type=ChangeType.UPDATE,
                memory_type=MemoryType.WORKING,
                key=key,
                value=value,
                timestamp=datetime.now(timezone.utc),
            ))
```

## 3. 推送流程

```
┌─────────────────┐
│ Memory Update   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  PushStrategy   │
│  .should_push() │
└────────┬────────┘
         │
    ┌────┴────┐
    │  Yes    │  No
    ▼         ▼
┌────────┐  ┌────────┐
│Immediate│  │ Queue  │
│  Push   │  │ Buffer │
└────────┘  └────────┘
                │
                ▼
         ┌────────────┐
         │  Flush()   │ (batch_size or timer)
         └────────────┘
```

## 4. 验收标准

| ID | 测试项 | 验收条件 |
|----|--------|----------|
| T1 | 立即推送 | 变化立即写入持久化 |
| T2 | 批量推送 | 累积 N 条后批量写入 |
| T3 | 定时推送 | 定时器触发 flush |
| T4 | 优先级 | 高优先级变化优先处理 |
| T5 | 持久化 | 推送失败自动重试 |

## 5. 实施计划

| 步骤 | 任务 | 预计时间 |
|------|------|----------|
| 1 | MemoryChange 数据结构 | 0.5h |
| 2 | PushStrategy 接口与实现 | 1h |
| 3 | MemoryPushService 核心 | 2h |
| 4 | 与 EnhancedSession 集成 | 1h |
| 5 | 测试 | 2h |

## 6. Review 要点

- [ ] @Architect: 架构合理性
- [ ] @Devil: 异常处理和重试机制
- [ ] @Sage: 性能影响评估
- [ ] @Keeper: 安全性（敏感数据）
