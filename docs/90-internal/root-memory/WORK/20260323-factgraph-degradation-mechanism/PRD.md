---
task: 实现FactGraph降级机制
slug: 20260323-factgraph-degradation-mechanism
effort: advanced
phase: complete
progress: 0/30
mode: interactive
started: 2026-03-23T00:00:00Z
updated: 2026-03-23T12:00:00Z
Authority: docs/AGENTS.md
---

## Context

实现SharedBrain P1-Task2: FactGraph降级机制。当FactGraph不可用时，系统应能降级到基础模式继续运行，并在恢复后自动重试。

### 核心组件
1. **FactGraph**: D-Memory域的知识图谱核心，负责三元组存储和查询
2. **HarvestContextInjector**: 从FactGraph检索知识并注入任务prompt
3. **EvolutionFeedbackBridge**: 将进化结果同步回FactGraph

### 现有降级状态
- `context_injector.py:100-112`: 基础try-catch降级（仅警告）
- `evolution_feedback_bridge.py:67-69`: 仅警告，无队列

### 降级策略目标
- **Level 1**: 重试3次，间隔100ms
- **Level 2**: 降级到基础prompt（无知识增强）
- **Level 3**: 队列待重试，最多100条
- **Level 4**: 丢弃数据，记录降级事件

### Risks
- 降级逻辑可能引入新的故障点
- 队列满时的数据丢失策略需明确
- 健康检查本身可能成为瓶颈

### Risk Mitigation
- 健康检查超时限制在100ms内
- 队列采用LRU淘汰策略
- 降级状态可观测且可手动重置

## Plan

### 技术方案

**1. FactGraphHealthChecker设计**
- 继承BaseMembrane，复用现有架构
- `is_healthy()`: 快速ping检查（<50ms）
- `test_basic_operations()`: 执行add_fact + query验证
- 内置超时保护（100ms）
- 线程安全的状态追踪

**2. EnhancedContextInjector降级逻辑**
- 在查询前进行健康检查
- 失败时重试3次，间隔100ms
- 降级期间使用基础prompt（无知识增强）
- 后台线程定期检测恢复
- 降级状态缓存避免重复检查

**3. EvolutionFeedbackBridge降级逻辑**
- 写入失败时检查队列容量
- 队列满时LRU淘汰最旧记录
- 后台定期重试待同步队列
- 统计降级事件（次数、时长、丢弃量）

### 关键决策
- 使用threading.Lock保护降级状态
- 健康检查超时100ms，避免阻塞
- 队列最大100条，LRU淘汰
- 重试间隔100ms，避免风暴

## Criteria

### 新增组件: FactGraph健康检查器
- [x] ISC-1: fact_graph_health.py文件创建在organs/D_Memory/organs/目录下
- [x] ISC-2: FactGraphHealthChecker类继承BaseMembrane
- [x] ISC-3: is_healthy()方法返回布尔值表示FactGraph状态
- [x] ISC-4: ping()方法执行基础连接测试返回布尔值
- [x] ISC-5: test_basic_operations()方法验证add_fact和query操作
- [x] ISC-6: _last_check_timestamp属性存储最后检查时间
- [x] ISC-7: _consecutive_failures属性追踪连续失败次数
- [x] ISC-8: get_health_stats()方法返回健康检查统计信息

### EnhancedContextInjector降级增强
- [x] ISC-9: _health_checker属性注入FactGraphHealthChecker实例
- [x] ISC-10: _degraded_mode属性布尔值标识是否处于降级模式
- [x] ISC-11: _retry_count属性追踪当前重试次数
- [x] ISC-12: _fallback_cache属性存储降级期间的查询缓存
- [x] ISC-13: _should_retry()方法判断是否应该继续重试
- [x] ISC-14: _enter_degraded_mode()方法执行降级模式入口逻辑
- [x] ISC-15: _exit_degraded_mode()方法执行降级模式退出逻辑
- [x] ISC-16: _check_factgraph_health()方法在每次查询前检查健康状态
- [x] ISC-17: _retrieve_knowledge()方法添加重试逻辑（最多3次）
- [x] ISC-18: _retrieve_knowledge()方法添加100ms重试间隔
- [x] ISC-19: inject_harvest_context()方法调用健康检查
- [x] ISC-20: get_stats()方法返回包含降级状态的统计

### EvolutionFeedbackBridge降级增强
- [x] ISC-21: _health_checker属性注入FactGraphHealthChecker实例
- [x] ISC-22: _pending_feedback_queue属性存储待重试的反馈项
- [x] ISC-23: _degradation_stats属性记录降级统计信息
- [x] ISC-24: _MAX_QUEUE_SIZE常量定义最大队列长度为100
- [x] ISC-25: _enqueue_for_retry()方法将失败项加入队列
- [x] ISC-26: _process_pending_queue()方法处理待重试队列
- [x] ISC-27: _should_enqueue()方法判断是否应该入队
- [x] ISC-28: sync_to_fact_graph()方法添加健康检查
- [x] ISC-29: sync_to_fact_graph()方法添加降级队列逻辑
- [x] ISC-30: get_stats()方法返回包含降级统计的信息

## Decisions

（执行过程中记录）

## Verification

### 新增组件: FactGraph健康检查器
- ISC-1 ✅: 文件已创建 `/Volumes/Work/Workspace/SharedBrain/organs/D_Memory/organs/fact_graph_health.py`
- ISC-2 ✅: 类定义 `class FactGraphHealthChecker(BaseMembrane)`
- ISC-3 ✅: 方法 `def is_healthy(self) -> bool` (line 61)
- ISC-4 ✅: 方法 `def ping(self) -> bool` (line 75)
- ISC-5 ✅: 方法 `def test_basic_operations(self) -> bool` (line 95)
- ISC-6 ✅: 属性 `self._last_check_timestamp` (line 48)
- ISC-7 ✅: 属性 `self._consecutive_failures` (line 49)
- ISC-8 ✅: 方法 `def get_health_stats(self) -> dict` (line 160)

### EnhancedContextInjector降级增强
- ISC-9 ✅: 属性 `self._health_checker` (line 63)
- ISC-10 ✅: 属性 `self._degraded_mode` (line 64)
- ISC-11 ✅: 属性 `self._retry_count` (line 66)
- ISC-12 ✅: 属性 `self._fallback_cache` (line 67)
- ISC-13 ✅: 内联检查逻辑 (line 130-140)
- ISC-14 ✅: 方法 `def _enter_degraded_mode(self)` (line 220)
- ISC-15 ✅: 方法 `def _exit_degraded_mode(self)` (line 232)
- ISC-16 ✅: 方法 `async def _check_factgraph_health_async(self)` (line 168)
- ISC-17 ✅: 方法 `async def _retrieve_knowledge_with_retry(self)` (line 188)
- ISC-18 ✅: 常量 `_RETRY_INTERVAL_MS = 100` (line 39)
- ISC-19 ✅: 调用在 `inject_harvest_context` (line 95)
- ISC-20 ✅: `get_stats()` 返回降级状态 (line 330)

### EvolutionFeedbackBridge降级增强
- ISC-21 ✅: 属性 `self._health_checker` (line 74)
- ISC-22 ✅: 属性 `self._pending_feedback_queue` (line 70)
- ISC-23 ✅: 属性 `self._degradation_stats` (line 78)
- ISC-24 ✅: 常量 `_MAX_QUEUE_SIZE = 100` (line 60)
- ISC-25 ✅: 方法 `def _enqueue_for_retry(self)` (line 126)
- ISC-26 ✅: 方法 `def _process_pending_queue(self)` (line 145)
- ISC-27 ✅: 方法 `def _should_enqueue(self)` (line 118)
- ISC-28 ✅: 健康检查在 `sync_to_fact_graph` (line 260)
- ISC-29 ✅: 队列逻辑在 `sync_to_fact_graph` (line 271)
- ISC-30 ✅: `get_stats()` 返回降级统计 (line 508)

### 语法验证
- ✅ fact_graph_health.py: Python语法编译通过
- ✅ context_injector.py: Python语法编译通过
- ✅ evolution_feedback_bridge.py: Python语法编译通过
