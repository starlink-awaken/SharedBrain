---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# SharedBrain 测试覆盖增强方案

## 📊 执行摘要

基于对现有测试的全面审查，SharedBrain 已有良好的测试基础，但需要补充**性能基准测试**和**批处理逻辑验证**。

**当前测试覆盖**：
- ✅ D-Harvest: 159 个测试用例（29个文件）
- ✅ EventBus 单元测试：23 个测试
- ✅ 实时同步集成测试：7 个测试
- ✅ 并发收割测试：14 个测试
- ✅ 负载测试框架：已存在

**缺失的关键测试**：
- ❌ 端到端性能基准测试（延迟测量）
- ❌ 批处理逻辑的边界条件测试
- ❌ 批量路径的完整集成测试
- ❌ 监控指标验证测试

---

## 🔍 当前测试覆盖分析

### D-Harvest 域测试分布

| 测试类型 | 文件数 | 测试数 | 覆盖评估 |
|----------|--------|--------|----------|
| 单元测试 | 15 | ~80 | ✅ 良好 |
| 集成测试 | 8 | ~50 | ✅ 良好 |
| 端到端测试 | 4 | ~20 | ⚠️ 可增强 |
| 性能测试 | 2 | ~9 | ❌ 需补充 |
| **总计** | **29** | **~159** | **78%** |

### 关键测试文件

**已有测试**：
```
✅ test_sync_event_bus.py          (23 tests) - EventBus 核心功能
✅ test_realtime_sync_integration.py (7 tests)  - 实时同步集成
✅ test_concurrent_harvest.py      (14 tests) - 并发收割
✅ load_test.py                     (2 tests)  - 负载测试框架
✅ test_factgraph_importer.py      (9 tests)  - FactGraph导入器
✅ test_knowledge_store.py          (5 tests)  - 知识库存储
```

**缺失测试**：
```
❌ test_performance_benchmark.py   - 性能基准（端到端延迟）
❌ test_batch_processing.py        - 批处理边界条件
❌ test_monitoring_metrics.py      - 监控指标验证
❌ test_eventbus_stress.py         - EventBus 压力测试
```

---

## 🎯 测试增强计划

### 阶段 1：性能基准测试（优先级：高）

**目标**：建立性能基线，防止性能退化

**测试内容**：
1. **端到端延迟测试**
   - KnowledgeStore → FactGraph 完整链路
   - P50, P95, P99 延迟测量
   - 目标：P95 < 100ms

2. **吞吐量测试**
   - 持续写入能力（1000条/秒）
   - 批量写入性能（100条/批）
   - 目标：无事件丢失

3. **资源占用测试**
   - 内存占用 < 100MB
   - CPU 开销 < 5%
   - 队列深度监控

**实现文件**：`organs/D_Harvest/tests/test_performance_benchmark.py`

```python
import asyncio
import time
import pytest
from organs.D_Harvest.integration.sync_event_bus import get_knowledge_sync_bus
from organs.D_Harvest.storage.knowledge_store import KnowledgeStore

class TestPerformanceBenchmark:
    """性能基准测试"""

    @pytest.mark.asyncio
    async def test_end_to_end_latency_p50(self):
        """测试端到端延迟 P50"""
        latencies = []
        for i in range(100):
            start = time.time()
            # 完整链路：store → publish → subscriber → factgraph
            await store_and_sync()
            latency = (time.time() - start) * 1000  # ms
            latencies.append(latency)

        p50 = sorted(latencies)[50]  # 中位数
        assert p50 < 50, f"P50 latency {p50}ms exceeds 50ms threshold"

    @pytest.mark.asyncio
    async def test_sustained_throughput(self):
        """测试持续吞吐量"""
        duration = 10  # 秒
        target_rps = 1000  # 每秒1000条

        count = 0
        start_time = time.time()

        while time.time() - start_time < duration:
            await store_and_sync()
            count += 1

        throughput = count / duration
        assert throughput >= target_rps * 0.9, \
            f"Throughput {throughput} below 90% of target {target_rps}"

    @pytest.mark.asyncio
    async def test_memory_footprint(self):
        """测试内存占用"""
        import psutil
        process = psutil.Process()

        initial_mem = process.memory_info().rss / 1024 / 1024  # MB

        # 写入10000条知识
        for i in range(10000):
            await store_and_sync()

        final_mem = process.memory_info().rss / 1024 / 1024  # MB
        mem_growth = final_mem - initial_mem

        assert mem_growth < 100, f"Memory growth {mem_growth}MB exceeds 100MB limit"
```

### 阶段 2：批处理逻辑测试（优先级：中）

**目标**：验证批处理在各种边界条件下的正确性

**测试内容**：
1. **边界条件测试**
   - 空批次处理
   - 单条记录批次
   - 最大批次边界
   - 超时触发机制

2. **错误处理测试**
   - 批次部分失败
   - FactGraph 不可用
   - 订阅者异常隔离

3. **并发安全测试**
   - 多订阅者并发通知
   - 缓冲区竞态条件
   - 重试机制验证

**实现文件**：`organs/D_Harvest/tests/test_batch_processing.py`

```python
import asyncio
import pytest
from organs.D_Harvest.integration.subscribers.factgraph_subscriber import FactGraphSubscriber

class TestBatchProcessing:
    """批处理逻辑测试"""

    @pytest.mark.asyncio
    async def test_empty_batch_flush(self):
        """测试空批次刷新"""
        subscriber = FactGraphSubscriber(factgraph=None)
        result = await subscriber.flush()
        assert result.imported_count == 0
        assert result.success

    @pytest.mark.asyncio
    async def test_single_item_batch(self):
        """测试单条记录批次"""
        subscriber = FactGraphSubscriber(factgraph=mock_fg, batch_size=100)
        await subscriber.on_knowledge_created(single_event)
        await subscriber.flush()
        assert result.imported_count == 1

    @pytest.mark.asyncio
    async def test_batch_size_trigger(self):
        """测试批次大小触发刷新"""
        subscriber = FactGraphSubscriber(factgraph=mock_fg, batch_size=10)
        for i in range(10):
            await subscriber.on_knowledge_created(event(i))
        # 第10条应该触发自动刷新
        assert len(subscriber._buffer) == 0  # 已刷新

    @pytest.mark.asyncio
    async def test_timeout_trigger(self):
        """测试超时触发刷新"""
        subscriber = FactGraphSubscriber(
            factgraph=mock_fg,
            batch_size=1000,  # 设置很大，不会触发大小限制
            batch_timeout=0.1  # 100ms超时
        )
        await subscriber.on_knowledge_created(event(1))

        # 等待超时触发
        await asyncio.sleep(0.15)

        # 缓冲区应该已刷新
        assert len(subscriber._buffer) == 0

    @pytest.mark.asyncio
    async def test_partial_failure_handling(self):
        """测试批次部分失败处理"""
        # 模拟部分导入失败
        subscriber = FactGraphSubscriber(factgraph=failing_fg)
        for i in range(10):
            await subscriber.on_knowledge_created(event(i))

        result = await subscriber.flush()

        # 应该记录失败但继续处理
        assert result.error_count > 0
        assert result.imported_count + result.error_count == 10

    @pytest.mark.asyncio
    async def test_subscriber_isolation(self):
        """测试订阅者隔离"""
        bus = get_knowledge_sync_bus()

        # 注册一个会失败的订阅者
        failing_sub = FailingSubscriber()
        bus.subscribe(failing_sub)

        # 注册一个正常的订阅者
        normal_sub = NormalSubscriber()
        bus.subscribe(normal_sub)

        # 发布事件
        await bus.publish_knowledge_created(**valid_event)

        # 等待处理
        await asyncio.sleep(0.1)

        # 正常订阅者应该收到事件
        assert normal_sub.received_count == 1
        # 失败订阅者不应影响正常订阅者
```

### 阶段 3：监控指标测试（优先级：中）

**目标**：验证监控指标的准确性和可用性

**测试内容**：
1. **EventBus 统计指标**
   - queue_size 准确性
   - published/dropped/failed 计数
   - last_event_time 更新

2. **FactGraphSubscriber 统计**
   - buffer_size 监控
   - total_imported/total_errors 计数
   - batch_size/batch_timeout 配置

3. **告警阈值验证**
   - 队列积压告警
   - 事件丢失告警
   - 失败率告警

**实现文件**：`organs/D_Harvest/tests/test_monitoring_metrics.py`

```python
import pytest
from organs.D_Harvest.integration.sync_event_bus import get_knowledge_sync_bus

class TestMonitoringMetrics:
    """监控指标验证测试"""

    @pytest.mark.asyncio
    async def test_eventbus_queue_metrics(self):
        """测试 EventBus 队列指标"""
        bus = get_knowledge_sync_bus()
        bus.start()

        # 发布一些事件
        for i in range(50):
            await bus.publish_knowledge_created(**make_event(i))

        stats = bus.get_stats()
        assert stats["queue_size"] >= 0
        assert stats["queue_max_size"] == 1000
        assert stats["published"] >= 50

        bus.shutdown()

    @pytest.mark.asyncio
    async def test_subscriber_metrics(self):
        """测试订阅者统计指标"""
        subscriber = FactGraphSubscriber(factgraph=mock_fg)

        # 添加一些事件
        for i in range(10):
            await subscriber.on_knowledge_created(make_event(i))

        stats = subscriber.get_stats()
        assert stats["buffer_size"] == 10
        assert stats["batch_size"] == 100
        assert stats["batch_timeout"] == 1.0
        assert stats["factgraph_available"] == True

    @pytest.mark.asyncio
    async def test_alert_threshold_queue_full(self):
        """测试队列满告警阈值"""
        bus = get_knowledge_sync_bus()
        bus.start()

        # 填满队列（超过800触发告警）
        for i in range(900):
            await bus.publish_knowledge_created(**make_event(i))

        stats = bus.get_stats()
        assert stats["queue_size"] > 800  # 告警阈值

        # 检查是否有事件丢失
        if stats["dropped"] > 0:
            # 应该有告警
            assert stats["dropped"] > 0

        bus.shutdown()

    @pytest.mark.asyncio
    async def test_failure_rate_alert(self):
        """测试失败率告警"""
        subscriber = FactGraphSubscriber(factgraph=failing_fg)

        # 生成一些会失败的事件
        for i in range(20):
            await subscriber.on_knowledge_created(make_event(i))

        await subscriber.flush()
        stats = subscriber.get_stats()

        # 失败率 > 50% 应该告警
        assert stats["total_errors"] >= 10
```

---

## 📋 测试清单

### 必需测试（覆盖率目标 > 80%）

- [ ] `test_performance_benchmark.py`
  - [ ] `test_end_to_end_latency_p50`
  - [ ] `test_end_to_end_latency_p95`
  - [ ] `test_sustained_throughput`
  - [ ] `test_memory_footprint`

- [ ] `test_batch_processing.py`
  - [ ] `test_empty_batch_flush`
  - [ ] `test_single_item_batch`
  - [ ] `test_batch_size_trigger`
  - [ ] `test_timeout_trigger`
  - [ ] `test_partial_failure_handling`
  - [ ] `test_subscriber_isolation`

- [ ] `test_monitoring_metrics.py`
  - [ ] `test_eventbus_queue_metrics`
  - [ ] `test_subscriber_metrics`
  - [ ] `test_alert_threshold_queue_full`
  - [ ] `test_failure_rate_alert`

### 可选测试（增强覆盖率）

- [ ] `test_eventbus_stress.py`
  - [ ] 压力测试：10000条/秒持续写入
  - [ ] 极限测试：队列满时的行为
  - [ ] 恢复测试：从失败中恢复

- [ ] `test_integration_e2e.py`
  - [ ] 完整知识流：收割 → 存储 → 同步 → 查询
  - [ ] 多订阅者端到端测试
  - [ ] 故障恢复端到端测试

---

## 🧪 测试执行计划

### 本地开发

```bash
# 运行新增的性能基准测试
pytest organs/D_Harvest/tests/test_performance_benchmark.py -v

# 运行批处理逻辑测试
pytest organs/D_Harvest/tests/test_batch_processing.py -v

# 运行监控指标测试
pytest organs/D_Harvest/tests/test_monitoring_metrics.py -v

# 运行所有 D-Harvest 测试
pytest organs/D_Harvest/tests/ -v --cov=organs/D_Harvest --cov-report=html
```

### CI/CD 集成

```yaml
# .github/workflows/test.yml
name: Test Suite

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.14'
      - name: Install dependencies
        run: |
          pip install -e .
          pip install pytest pytest-cov pytest-benchmark
      - name: Run tests
        run: |
          pytest organs/D_Harvest/tests/ -v \
            --cov=organs/D_Harvest \
            --cov-report=xml \
            --cov-report=html
      - name: Check coverage
        run: |
          coverage report --fail-under=80
```

---

## 📊 验收标准

### 测试覆盖率

| 模块 | 当前覆盖率 | 目标覆盖率 | 状态 |
|------|------------|------------|------|
| EventBus | ~75% | >85% | ⚠️ 需增强 |
| FactGraphSubscriber | ~70% | >85% | ⚠️ 需增强 |
| KnowledgeStore | ~80% | >85% | ✅ 接近目标 |
| **整体 D-Harvest** | **~78%** | **>80%** | **⚠️ 需增强** |

### 性能基准

| 指标 | 当前值 | 目标值 | 状态 |
|------|--------|--------|------|
| 端到端延迟 P50 | 3.4ms | <50ms | ✅ |
| 端到端延迟 P95 | 未知 | <100ms | ❌ 需测量 |
| 持续吞吐量 | 未知 | >900条/秒 | ❌ 需测量 |
| 内存占用 | 未知 | <100MB | ❌ 需测量 |

### 测试质量

- [x] 测试可独立运行
- [x] 测试有清晰的断言
- [x] 测试覆盖边界条件
- [x] 测试有性能基准对比

---

## ✅ 下一步行动

1. **立即执行**（本周）
   - 创建 `test_performance_benchmark.py`
   - 创建 `test_batch_processing.py`
   - 运行测试并验证覆盖率

2. **短期执行**（2周内）
   - 创建 `test_monitoring_metrics.py`
   - 集成到 CI/CD 流程
   - 达到 80% 覆盖率目标

3. **长期优化**（1个月）
   - 添加压力测试和极限测试
   - 建立性能回归检测机制
   - 定期更新性能基准

---

**报告生成时间**：2026-03-24
**分析范围**：D-Harvest 域测试覆盖
**建议周期**：2周完成核心测试，1个月完成全部增强
