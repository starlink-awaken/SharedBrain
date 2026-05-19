---
Type: Document
Status: ACTIVE
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
# Knowledge Sync Event Bus - 架构设计文档

## 版本信息

- **版本**: 1.0.0
- **作者**: SharedBrain Team
- **日期**: 2026-03-24
- **状态**: 设计阶段

## 概述

### 目标

设计事件驱动的知识同步架构，将KnowledgeStore的知识变更实时推送到FactGraph和Workers，解决当前批量导入的延迟问题。

### 核心价值

- **实时性**: 知识变更后5秒内到达FactGraph
- **解耦**: 发布-订阅模式，组件松耦合
- **可靠性**: 事件不丢失，支持重试
- **向后兼容**: 保留批量导入作为兜底

## 架构概览

### 系统边界

```
┌─────────────────────────────────────────────────────────────────────┐
│                         D-Harvest Domain                           │
│                                                                      │
│  ┌──────────────┐         ┌──────────────────────────────────┐     │
│  │KnowledgeStore│────────>│  KnowledgeSyncEventBus           │     │
│  └──────────────┘         │  (Event Publisher)               │     │
│                            │  - publish_knowledge_created()   │     │
│                            │  - publish_knowledge_updated()   │     │
│                            │  - publish_knowledge_deleted()   │     │
│                            └─────────────┬────────────────────┘     │
│                                          │                          │
│                                          │ Events                   │
│                                          v                          │
│                            ┌──────────────────────────────────┐     │
│                            │  EventBus Queue                  │     │
│                            │  (asyncio.Queue, max=1000)       │     │
│                            └─────────────┬────────────────────┘     │
│                                          │                          │
│                                          │ Dispatch                 │
│                                          v                          │
│                            ┌──────────────────────────────────┐     │
│                            │  SubscriberRegistry              │     │
│                            │  - FactGraphSubscriber          │     │
│                            │  - WorkerSubscriber             │     │
│                            └─────────────┬────────────────────┘     │
│                                          │                          │
│                    ┌─────────────────────┼─────────────────────┐    │
│                    │                     │                     │    │
│                    v                     v                     v    │
│         ┌──────────────────┐   ┌──────────────────┐   ┌──────────┐ │
│         │FactGraph         │   │Workers           │   │Future    │ │
│         │Subscriber        │   │Subscriber        │   │Subscribers│ │
│         │                  │   │                  │   │          │ │
│         │- Batch import    │   │- Cache invalid.. │   │- Search  │ │
│         │- Retry logic     │   │- Debounce        │   │- Analytics│ │
│         └──────────────────┘   └──────────────────┘   └──────────┘ │
└─────────────────────────────────────────────────────────────────────┘
        │                               │
        v                               v
┌──────────────┐                  ┌─────────┐
│D-Memory      │                  │D-Execution│
│FactGraph     │                  │Workers   │
└──────────────┘                  └─────────┘
```

## 核心组件

### 1. KnowledgeSyncEventBus

**职责**: 进程级事件总线，提供发布-订阅服务

**关键设计**:
- 单例模式，进程内唯一实例
- 异步队列（asyncio.Queue），有界（MAX_QUEUE_SIZE=1000）
- 非阻塞发布，队列满时丢弃事件并记录
- 并发通知订阅者，单个失败不影响其他

**API接口**:
```python
class KnowledgeSyncEventBus:
    async def publish_knowledge_created(item_id, uri, title, quality_score, metadata) -> str
    async def publish_knowledge_updated(item_id, uri, title, quality_score, changes, metadata) -> str
    async def publish_knowledge_deleted(item_id, uri) -> str
    async def publish_batch(items) -> str
    def subscribe(subscriber: IKnowledgeSubscriber) -> None
    def unsubscribe(subscriber_id: str) -> bool
```

### 2. 事件类型

继承BOSEvent保持兼容性：

```python
@dataclass
class KnowledgeEvent(BOSEvent):
    payload: dict[str, Any]
    timestamp: float
    event_id: str
    event_type: str
    source: str = "knowledge_store"

class KnowledgeEventType:
    CREATED = "knowledge_created"
    UPDATED = "knowledge_updated"
    DELETED = "knowledge_deleted"
    BATCH_CREATED = "knowledge_batch_created"
```

### 3. 订阅者接口

```python
class IKnowledgeSubscriber(ABC):
    @abstractmethod
    async def on_knowledge_created(self, event: KnowledgeEvent) -> None: ...

    @abstractmethod
    async def on_knowledge_updated(self, event: KnowledgeEvent) -> None: ...

    @abstractmethod
    async def on_knowledge_deleted(self, event: KnowledgeEvent) -> None: ...

    @abstractmethod
    async def on_knowledge_batch(self, event: KnowledgeEvent) -> None: ...
```

### 4. FactGraphSubscriber

**职责**: 接收知识事件，批量导入FactGraph

**优化策略**:
- 批量攒批：100条或1秒超时
- 失败重试：最多3次
- 幂等性：通过factgraph_synced标记

**流程**:
```
on_knowledge_created() → [buffer] → flush_condition → _import_batch() → mark_factgraph_synced()
```

### 5. WorkerSubscriber

**职责**: 通知Workers缓存失效

**优化策略**:
- 防抖机制：5秒内多次变更合并为一次通知
- 通过现有EventBus发送knowledge_cache_invalidated事件

## 数据流

### 创建流程

```
1. KnowledgeStore.store_knowledge()
   └─> 创建知识条目，返回item_id

2. KnowledgeSyncEventBus.publish_knowledge_created()
   └─> 创建KnowledgeCreatedEvent
   └─> 放入异步队列

3. EventBus._process_events()
   └─> 从队列取出事件
   └─> 分发给所有订阅者

4. FactGraphSubscriber.on_knowledge_created()
   └─> 加入批量缓冲区
   └─> 检查刷新条件

5. 批量刷新触发时
   └─> 转换为三元组
   └─> 调用FactGraph.add_facts()
   └─> 标记factgraph_synced

6. WorkerSubscriber.on_knowledge_created()
   └─> 触发防抖计时器
   └─> 发送缓存失效通知
```

## 配置参数

### EventBusConfig

| 参数 | 默认值 | 说明 |
|------|--------|------|
| MAX_QUEUE_SIZE | 1000 | 事件队列最大容量 |
| MAX_SUBSCRIBERS | 50 | 最大订阅者数量 |
| PUBLISH_TIMEOUT | 1.0s | 发布超时 |
| BATCH_SIZE | 100 | 批量导入大小 |
| BATCH_TIMEOUT | 1.0s | 批量超时 |
| MAX_RETRY_COUNT | 3 | 最大重试次数 |
| RETRY_DELAY_MS | 100 | 重试延迟 |

### FactGraphSubscriberConfig

| 参数 | 默认值 | 说明 |
|------|--------|------|
| batch_size | 100 | 批量攒批大小 |
| batch_timeout | 1.0s | 批量超时 |

### WorkerSubscriberConfig

| 参数 | 默认值 | 说明 |
|------|--------|------|
| debounce_seconds | 5.0s | 防抖时间 |
| notify_on_batch | False | 批量事件是否通知 |

## 性能目标

| 指标 | 目标 | 说明 |
|------|------|------|
| 端到端延迟 | <5秒 | KnowledgeStore → FactGraph |
| 吞吐量 | 1000条/秒 | 持续写入能力 |
| 内存占用 | <100MB | 队列+缓冲区 |
| CPU开销 | <5% | 后台处理协程 |

## 可靠性保证

### 1. 事件不丢失

- 有界队列：满时丢弃，记录统计
- 可选持久化：未来版本可增加磁盘队列

### 2. 订阅者隔离

- 每个订阅者独立任务
- 单个失败不影响其他
- 失败订阅者自动重试

### 3. 幂等性

- factgraph_synced标记避免重复导入
- 事件ID用于去重

### 4. 降级策略

- EventBus不可用时，继续使用批量导入
- FactGraph不可用时，事件记录但不导入

## 向后兼容

### 现有功能保留

- FactGraphImporter批量导入继续可用
- 作为兜底机制处理失败事件

### 迁移路径

1. 阶段1：部署事件总线，与批量导入并行
2. 阶段2：监控事件总线性能
3. 阶段3：逐步切换到实时同步
4. 阶段4：批量导入作为兜底保留

## 监控指标

### 事件总线指标

```python
{
    "running": bool,
    "subscriber_count": int,
    "queue_size": int,
    "published": int,
    "delivered": int,
    "failed": int,
    "dropped": int,
    "last_event_type": str,
    "last_event_time": float,
}
```

### 订阅者指标

```python
# FactGraphSubscriber
{
    "buffer_size": int,
    "total_imported": int,
    "total_errors": int,
    "batch_size": int,
    "factgraph_available": bool,
}

# WorkerSubscriber
{
    "events_received": int,
    "notifications_sent": int,
    "pending_notification": bool,
    "debounce_seconds": float,
}
```

## 扩展点

### 未来订阅者

- **SearchSubscriber**: 更新搜索索引
- **AnalyticsSubscriber**: 发送分析事件
- **NotificationSubscriber**: 用户通知
- **ReplicationSubscriber**: 跨节点复制

### 事件类型扩展

- KnowledgeValidatedEvent: 验证完成
- KnowledgeIndexedEvent: 索引完成
- KnowledgeArchivedEvent: 归档事件

## 安全考虑

### 事件注入防护

- 仅KnowledgeStore可发布事件
- 事件payload包含校验和

### 访问控制

- 订阅者注册需要权限
- FactGraph导入需要特殊权限

## 测试策略

### 单元测试

- 事件发布/订阅
- 订阅者行为
- 错误处理

### 集成测试

- 端到端同步流程
- FactGraph集成
- Workers通知

### 性能测试

- 1000条/秒压力测试
- 延迟测试（P50, P95, P99）
- 内存占用测试

## 部署说明

### 启动流程

```python
# 在daemon启动时
bus = get_knowledge_sync_bus()
bus.start()

# 注册订阅者
bus.subscribe(FactGraphSubscriber(factgraph=fg))
bus.subscribe(WorkerSubscriber())
```

### 关闭流程

```python
# 优雅关闭
bus.shutdown()
```

### 配置示例

```python
# config.py
KNOWLEDGE_SYNC_CONFIG = {
    "enabled": True,
    "batch_size": 100,
    "batch_timeout": 1.0,
    "max_queue_size": 1000,
    "debounce_seconds": 5.0,
}
```

## 故障处理

### EventBus启动失败

- 降级到批量导入模式
- 记录错误日志

### FactGraph不可用

- 事件继续发布
- 订阅者记录失败
- 定期重试连接

### Workers离线

- 事件丢弃（不通知）
- Workers重连后全量刷新
