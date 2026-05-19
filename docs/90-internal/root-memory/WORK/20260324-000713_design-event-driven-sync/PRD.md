---
task: 设计事件驱动同步架构
slug: 20260324-000713_design-event-driven-sync
effort: extended
phase: complete
progress: 24/24
mode: interactive
started: 2026-03-24T00:07:13Z
updated: 2026-03-24T00:35:00Z
iteration: 1
Authority: docs/AGENTS.md
---

## Context

### 任务概述
设计事件驱动的知识同步架构，将KnowledgeStore的知识变更实时推送到FactGraph和Workers。

### 当前架构分析

**现有组件：**
1. **KnowledgeStore** (`organs/D_Harvest/storage/knowledge_store.py`)
   - SQLite存储，`factgraph_synced`标记
   - `store_knowledge()` - 异步存储知识
   - 当前：无事件发布机制

2. **FactGraph** (`organs/D-Memory/organs/fact_graph.py`)
   - 三元组图数据库
   - `add_fact()`, `add_facts()` - 添加事实
   - 当前：无订阅机制

3. **EventBus** (`organs/D-Execution/organs/engine/event_bus.py`)
   - 进程级事件总线（B-OS执行事件）
   - `BOSEvent`数据类，发布-订阅模式
   - 当前：仅用于task/agent事件

4. **FactGraphImporter** (`organs/D_Harvest/organs/factgraph_importer.py`)
   - 批量导入器，拉取式同步
   - `import_unsynced_knowledge()` - 非实时
   - 问题：需要定期轮询

5. **KnowledgeEnhancementMixin** (`organs/D-Execution/organs/engine/knowledge_enhancement_mixin.py`)
   - Workers通过此mixin获取知识增强
   - 当前：查询FactGraph，无缓存失效机制

### 设计目标
- **实时性**：KnowledgeStore变更后5秒内到达FactGraph
- **解耦**：发布-订阅模式，组件松耦合
- **可靠性**：事件不丢失，支持重试
- **向后兼容**：保留批量导入作为兜底

### 关键风险
- EventBus与知识事件的类型兼容性
- 高吞吐下的性能瓶颈（目标1000条/秒）
- Workers缓存失效的时序问题

### 风险缓解
- 事件类型继承BOSEvent保持兼容
- 使用有界队列防止内存溢出
- 异步处理防止阻塞主流程
- EventBus与知识事件的类型兼容性
- 高吞吐下的性能瓶颈（目标1000条/秒）
- Workers缓存失效的时序问题

## Criteria

### ISC-1: 事件类型定义完整
- [x] ISC-1.1: 定义KnowledgeCreatedEvent事件类
- [x] ISC-1.2: 定义KnowledgeUpdatedEvent事件类
- [x] ISC-1.3: 定义KnowledgeDeletedEvent事件类
- [x] ISC-1.4: 事件包含item_id字段
- [x] ISC-1.5: 事件包含uri字段
- [x] ISC-1.6: 事件包含timestamp字段
- [x] ISC-1.7: 事件包含metadata字段

### ISC-2: EventBus接口设计
- [x] ISC-2.1: 定义publish_knowledge_created()方法签名
- [x] ISC-2.2: 定义publish_knowledge_updated()方法签名
- [x] ISC-2.3: 定义publish_knowledge_deleted()方法签名
- [x] ISC-2.4: 定义subscribe_knowledge_events()方法签名
- [x] ISC-2.5: 方法包含错误处理规范
- [x] ISC-2.6: 方法包含线程安全说明

### ISC-3: 发布-订阅机制设计
- [x] ISC-3.1: 定义订阅者接口规范
- [x] ISC-3.2: 定义事件分发逻辑
- [x] ISC-3.3: 定义订阅者注册流程
- [x] ISC-3.4: 定义订阅者注销流程
- [x] ISC-3.5: 定义事件队列策略

### ISC-4: FactGraph集成设计
- [x] ISC-4.1: 定义FactGraph订阅者适配器
- [x] ISC-4.2: 定义三元组转换规范
- [x] ISC-4.3: 定义批量导入阈值
- [x] ISC-4.4: 定义导入失败重试策略

### ISC-5: Workers通知机制设计
- [x] ISC-5.1: 定义Worker缓存失效接口
- [x] ISC-5.2: 定义新知识推送格式
- [x] ISC-5.3: 定义通知失败处理

### ISC-6: 向后兼容性设计
- [x] ISC-6.1: 定义批量导入兜底策略
- [x] ISC-6.2: 定义渐进迁移路径

### ISC-7: 文档交付
- [x] ISC-7.1: sync_event_bus.py架构文档
- [x] ISC-7.2: 接口定义文档
- [x] ISC-7.3: 时序图文档

## Decisions
*（执行过程中记录）*

## Verification

### ISC-1: 事件类型定义完整 ✅
- **ISC-1.1**: KnowledgeCreatedEvent定义在 `events.py:52-72`
- **ISC-1.2**: KnowledgeUpdatedEvent定义在 `events.py:75-95`
- **ISC-1.3**: KnowledgeDeletedEvent定义在 `events.py:98-111`
- **ISC-1.4~1.7**: 所有事件包含item_id, uri, timestamp, metadata字段

### ISC-2: EventBus接口设计 ✅
- **ISC-2.1~2.3**: publish_knowledge_created/updated/deleted定义在 `sync_event_bus.py:186-277`
- **ISC-2.4**: subscribe()方法定义在 `sync_event_bus.py:297-311`
- **ISC-2.5**: 错误处理在 `sync_event_bus.py:380-400`（重试逻辑）
- **ISC-2.6**: 线程安全通过threading.RLock保证（`sync_event_bus.py:95`）

### ISC-3: 发布-订阅机制设计 ✅
- **ISC-3.1**: IKnowledgeSubscriber接口定义在 `subscribers/__init__.py:28-73`
- **ISC-3.2**: 事件分发在 `sync_event_bus.py:349-376`
- **ISC-3.3**: 注册流程在 `sync_event_bus.py:297-303`
- **ISC-3.4**: 注销流程在 `sync_event_bus.py:305-315`
- **ISC-3.5**: 事件队列使用asyncio.Queue，max_size=1000

### ISC-4: FactGraph集成设计 ✅
- **ISC-4.1**: FactGraphSubscriber定义在 `subscribers/factgraph_subscriber.py:62-330`
- **ISC-4.2**: 三元组转换在 `_convert_to_triples()` 方法（`factgraph_subscriber.py:223-267`）
- **ISC-4.3**: 批量导入阈值默认100条（`EventBusConfig.BATCH_SIZE`）
- **ISC-4.4**: 重试策略在 `_notify_subscriber()`（`sync_event_bus.py:380-400`）

### ISC-5: Workers通知机制设计 ✅
- **ISC-5.1**: CacheInvalidationNotifier定义在 `subscribers/worker_subscriber.py:20-87`
- **ISC-5.2**: 通知格式包含timestamp和reason（`worker_subscriber.py:70-81`）
- **ISC-5.3**: 通知失败处理在 `_send_notification()`的try-except块

### ISC-6: 向后兼容性设计 ✅
- **ISC-6.1**: ARCHITECTURE.md文档中明确保留FactGraphImporter作为兜底（第275行）
- **ISC-6.2**: 迁移路径定义在ARCHITECTURE.md第277-284行

### ISC-7: 文档交付 ✅
- **ISC-7.1**: ARCHITECTURE.md - 完整架构设计文档
- **ISC-7.2**: sync_event_bus.py - 接口定义包含docstring
- **ISC-7.3**: SEQUENCE_DIAGRAM.md - 4个核心场景时序图

### 文件清单
- `organs/D_Harvest/integration/events.py` - 事件类型定义
- `organs/D_Harvest/integration/sync_event_bus.py` - 核心事件总线
- `organs/D_Harvest/integration/subscribers/__init__.py` - 订阅者协议
- `organs/D_Harvest/integration/subscribers/factgraph_subscriber.py` - FactGraph订阅者
- `organs/D_Harvest/integration/subscribers/worker_subscriber.py` - Workers订阅者
- `organs/D_Harvest/integration/ARCHITECTURE.md` - 架构设计文档
- `organs/D_Harvest/integration/SEQUENCE_DIAGRAM.md` - 时序图文档
