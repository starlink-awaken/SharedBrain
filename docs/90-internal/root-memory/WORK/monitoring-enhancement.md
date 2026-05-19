---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# SharedBrain 性能监控增强方案

## 📊 执行摘要

SharedBrain **已有完善的监控基础设施**（D-Harvest observability 模块），需要将 EventBus 和 FactGraphSubscriber 的指标集成到现有系统中。

**关键发现**：
- ✅ `HarvestMetricsCollector` - 完整的 Prometheus 指标收集器
- ✅ 支持 Counter/Gauge/Histogram 三种指标类型
- ✅ 线程安全，支持 Prometheus 文本格式导出
- ✅ 已有 Prometheus + Grafana 集成配置
- ⚠️ **EventBus 和 FactGraphSubscriber 的指标未集成**

---

## 🔍 现有监控能力评估

### 已有监控组件

| 组件 | 文件 | 状态 | 能力 |
|------|------|------|------|
| **指标收集器** | `observability/metrics_collector.py` | ✅ | Counter/Gauge/Histogram |
| **指标规范** | `observability/METRICS_SPECIFICATION.md` | ✅ | 完整的指标定义 |
| **Prometheus 集成** | `observability/prometheus_server.py` | ✅ | HTTP 端点支持 |
| **Grafana 仪表板** | `observability/grafana-dashboard.json` | ✅ | 可视化配置 |
| **告警规则** | `monitoring/alerts.yml` | ✅ | 告警阈值定义 |

### 现有指标类型

**已注册的指标**：
```python
# 收割指标
- harvest_duration_seconds (Histogram)
- harvests_total (Counter)
- items_harvested_total (Counter)
- harvest_errors_total (Counter)
- harvest_error_rate (Gauge)

# 调度指标
- scheduler_jobs_total (Gauge)
- scheduler_running_jobs (Gauge)
- schedule_execution_delay_seconds (Histogram)

# 质量指标
- quality_score (Histogram)
- quality_gate_passed_total (Counter)
- quality_gate_failed_total (Counter)

# 存储指标
- storage_insert_duration_seconds (Histogram)
- storage_query_duration_seconds (Histogram)
- storage_items_total (Gauge)
- sync_factgraph_lag_items (Gauge)

# 资源指标
- db_connections_active (Gauge)
- db_connections_idle (Gauge)
- cache_hit_rate (Gauge)
```

### API 使用示例

```python
from organs.D_Harvest.observability.metrics_collector import get_global_collector

# 获取全局收集器
collector = get_global_collector()

# Counter: 计数增加
collector.inc("items_processed_total", 10.0, labels={"source": "github"})

# Gauge: 设置值
collector.set("queue_size", 42.0, labels={"queue": "eventbus"})

# Histogram: 记录观测值
collector.observe("processing_duration_seconds", 0.123, labels={"stage": "extract"})

# 导出到 Prometheus
prometheus_text = collector.export_prometheus()
```

---

## 🎯 监控增强方案

### 阶段 1：EventBus 指标集成（优先级：高）

**目标**：将 EventBus 的统计指标暴露到 Prometheus

**实现文件**：`organs/D_Harvest/integration/eventbus_metrics.py`

```python
# ---
# domain: D-Harvest
# layer: integration
# status: active
# ---
"""
EventBus 监控指标集成

将 KnowledgeSyncEventBus 的统计信息暴露到 Prometheus。
"""
from __future__ import annotations

import logging
from typing import Any

from .sync_event_bus import KnowledgeSyncEventBus
from ..observability.metrics_collector import get_global_collector

_logger = logging.getLogger(__name__)


class EventBusMetrics:
    """EventBus 监控指标发布器"""

    # 指标名称常量
    QUEUE_SIZE = "eventbus_queue_size"
    PUBLISHED_TOTAL = "eventbus_published_total"
    DELIVERED_TOTAL = "eventbus_delivered_total"
    FAILED_TOTAL = "eventbus_failed_total"
    DROPPED_TOTAL = "eventbus_dropped_total"
    SUBSCRIBER_COUNT = "eventbus_subscriber_count"

    def __init__(self):
        self._collector = get_global_collector()
        self._last_stats = {}

    def publish_stats(self, stats: dict[str, Any]) -> None:
        """
        发布 EventBus 统计到监控系统

        Args:
            stats: EventBus.get_stats() 返回的统计字典
        """
        # 队列深度
        queue_size = stats.get("queue_size", 0)
        self._collector.set(
            self.QUEUE_SIZE,
            float(queue_size),
            labels={"component": "knowledge_sync_bus"}
        )

        # 发布计数
        published = stats.get("published", 0)
        if published > self._last_stats.get("published", 0):
            delta = published - self._last_stats.get("published", 0)
            self._collector.inc(
                self.PUBLISHED_TOTAL,
                delta,
                labels={"component": "knowledge_sync_bus"}
            )

        # 投递计数
        delivered = stats.get("delivered", 0)
        if delivered > self._last_stats.get("delivered", 0):
            delta = delivered - self._last_stats.get("delivered", 0)
            self._collector.inc(
                self.DELIVERED_TOTAL,
                delta,
                labels={"component": "knowledge_sync_bus"}
            )

        # 失败计数
        failed = stats.get("failed", 0)
        if failed > self._last_stats.get("failed", 0):
            delta = failed - self._last_stats.get("failed", 0)
            self._collector.inc(
                self.FAILED_TOTAL,
                delta,
                labels={"component": "knowledge_sync_bus"}
            )

        # 丢弃计数
        dropped = stats.get("dropped", 0)
        if dropped > self._last_stats.get("dropped", 0):
            delta = dropped - self._last_stats.get("dropped", 0)
            self._collector.inc(
                self.DROPPED_TOTAL,
                delta,
                labels={"component": "knowledge_sync_bus"}
            )

        # 订阅者数量
        subscriber_count = stats.get("subscriber_count", 0)
        self._collector.set(
            self.SUBSCRIBER_COUNT,
            float(subscriber_count),
            labels={"component": "knowledge_sync_bus"}
        )

        # 更新缓存
        self._last_stats = stats.copy()

        _logger.debug(
            f"EventBus metrics published: queue={queue_size}, "
            f"published={published}, delivered={delivered}, "
            f"failed={failed}, dropped={dropped}"
        )


# 全局单例
_metrics_publisher: EventBusMetrics | None = None


def get_eventbus_metrics() -> EventBusMetrics:
    """获取 EventBus 指标发布器单例"""
    global _metrics_publisher
    if _metrics_publisher is None:
        _metrics_publisher = EventBusMetrics()
    return _metrics_publisher
```

**集成到 EventBus**：

```python
# sync_event_bus.py 修改

class KnowledgeSyncEventBus:
    def __init__(self):
        # ... 现有初始化代码 ...

        # 新增：集成监控
        from .integration.eventbus_metrics import get_eventbus_metrics
        self._metrics = get_eventbus_metrics()

    async def _process_events(self) -> None:
        """事件处理协程（增强版）"""
        _log.info("Event processing worker started")

        while self._running:
            try:
                event = await asyncio.wait_for(
                    self._event_queue.get(),
                    timeout=1.0
                )

                await self._dispatch_event(event)

                # 新增：定期发布监控指标（每10个事件）
                stats = self.get_stats()
                if stats["published"] % 10 == 0:
                    self._metrics.publish_stats(stats)

            except asyncio.TimeoutError:
                # 超时时也发布一次指标
                stats = self.get_stats()
                self._metrics.publish_stats(stats)
                continue
            except asyncio.CancelledError:
                break
            except Exception as exc:
                _log.error(f"Event processing error: {exc}", exc_info=True)
```

### 阶段 2：FactGraphSubscriber 指标集成（优先级：高）

**目标**：监控 FactGraphSubscriber 的批处理性能

**实现文件**：`organs/D_Harvest/integration/subscriber_metrics.py`

```python
# ---
# domain: D-Harvest
# layer: integration
# status: active
# ---
"""
FactGraphSubscriber 监控指标集成
"""
from __future__ import annotations

import logging
import time
from typing import Any

from ..observability.metrics_collector import get_global_collector

_logger = logging.getLogger(__name__)


class FactGraphSubscriberMetrics:
    """FactGraphSubscriber 监控指标发布器"""

    # 指标名称常量
    BUFFER_SIZE = "factgraph_subscriber_buffer_size"
    TOTAL_IMPORTED = "factgraph_subscriber_imported_total"
    TOTAL_ERRORS = "factgraph_subscriber_errors_total"
    FLUSH_DURATION = "factgraph_subscriber_flush_duration_seconds"
    FLUSH_SIZE = "factgraph_subscriber_flush_size"
    BATCH_HIT_RATE = "factgraph_subscriber_batch_hit_rate"

    def __init__(self):
        self._collector = get_global_collector()
        self._last_flush_time = 0.0
        self._last_flush_size = 0

    def record_flush(
        self,
        imported_count: int,
        error_count: int,
        duration_seconds: float,
        triggered_by: str,  # "size" 或 "timeout"
    ) -> None:
        """
        记录批次刷新统计

        Args:
            imported_count: 成功导入的条目数
            error_count: 失败的条目数
            duration_seconds: 刷新耗时
            triggered_by: 触发原因
        """
        total = imported_count + error_count

        # 记录刷新大小
        self._collector.observe(
            self.FLUSH_SIZE,
            float(total),
            labels={"triggered_by": triggered_by}
        )

        # 记录刷新耗时
        self._collector.observe(
            self.FLUSH_DURATION,
            duration_seconds,
            labels={"triggered_by": triggered_by}
        )

        # 更新计数器
        self._collector.inc(
            self.TOTAL_IMPORTED,
            float(imported_count),
            labels={"status": "success"}
        )

        self._collector.inc(
            self.TOTAL_ERRORS,
            float(error_count),
            labels={"status": "failed"}
        )

        _logger.debug(
            f"FactGraphSubscriber flush metrics: "
            f"imported={imported_count}, errors={error_count}, "
            f"duration={duration_seconds:.3f}s, triggered_by={triggered_by}"
        )

    def update_buffer_size(self, buffer_size: int) -> None:
        """更新缓冲区大小指标"""
        self._collector.set(
            self.BUFFER_SIZE,
            float(buffer_size),
            labels={"component": "factgraph_subscriber"}
        )


# 全局单例
_subscriber_metrics: dict[str, FactGraphSubscriberMetrics] = {}


def get_subscriber_metrics(subscriber_id: str) -> FactGraphSubscriberMetrics:
    """获取订阅者指标发布器（每个订阅者一个实例）"""
    global _subscriber_metrics
    if subscriber_id not in _subscriber_metrics:
        _subscriber_metrics[subscriber_id] = FactGraphSubscriberMetrics()
    return _subscriber_metrics[subscriber_id]
```

**集成到 FactGraphSubscriber**：

```python
# factgraph_subscriber.py 修改

class FactGraphSubscriber(BaseSubscriber):
    def __init__(self, ...):
        super().__init__("FactGraphSubscriber")
        # ... 现有初始化代码 ...

        # 新增：集成监控
        from .subscriber_metrics import get_subscriber_metrics
        self._metrics = get_subscriber_metrics(self.subscriber_id)

    async def _flush_buffer(self) -> None:
        """刷新缓冲区到FactGraph（增强版）"""
        if not self._buffer:
            return

        batch = self._buffer.copy()
        start_time = asyncio.get_event_loop().time()

        try:
            result = await self._import_batch(batch)

            if result.success:
                self._buffer.clear()
                self._last_flush = asyncio.get_event_loop().time()

                # 记录成功刷新
                duration = asyncio.get_event_loop().time() - start_time
                self._metrics.record_flush(
                    imported_count=result.imported_count,
                    error_count=result.error_count,
                    duration_seconds=duration,
                    triggered_by="size" if len(batch) >= self._batch_size else "timeout"
                )

                if self._store and result.imported_ids:
                    try:
                        await self._store.mark_factgraph_synced(result.imported_ids)
                    except Exception as exc:
                        _log.warning(f"Failed to mark synced: {exc}")
            else:
                # 记录失败刷新
                duration = asyncio.get_event_loop().time() - start_time
                self._metrics.record_flush(
                    imported_count=0,
                    error_count=len(batch),
                    duration_seconds=duration,
                    triggered_by="flush_failed"
                )

            self._total_imported += result.imported_count
            self._total_errors += result.error_count

        except Exception as exc:
            # 记录异常
            duration = asyncio.get_event_loop().time() - start_time
            self._metrics.record_flush(
                imported_count=0,
                error_count=len(batch),
                duration_seconds=duration,
                triggered_by="exception"
            )
            _log.error(f"Flush exception: {exc}")

    async def on_knowledge_created(self, event: KnowledgeEvent) -> None:
        """处理知识创建事件（增强版）"""
        self._buffer.append(...)

        # 更新缓冲区大小指标
        self._metrics.update_buffer_size(len(self._buffer))

        # 检查是否需要刷新
        ...
```

### 阶段 3：告警规则配置（优先级：中）

**目标**：配置 Prometheus 告警规则

**实现文件**：`organs/D_Harvest/monitoring/knowledge_sync_alerts.yml`

```yaml
groups:
  - name: knowledge_sync_alerts
    interval: 30s
    rules:
      # 队列积压告警
      - alert: EventBusQueueBacklog
        expr: d_harvest_eventbus_queue_size > 800
        for: 5m
        labels:
          severity: warning
          component: knowledge_sync_bus
        annotations:
          summary: "EventBus 队列积压"
          description: "EventBus 队列深度 {{ $value }} > 800，持续5分钟"

      # 事件丢失告警
      - alert: EventBusDroppingEvents
        expr: rate(d_harvest_eventbus_dropped_total[5m]) > 0
        for: 1m
        labels:
          severity: critical
          component: knowledge_sync_bus
        annotations:
          summary: "EventBus 正在丢弃事件"
          description: "事件丢失率: {{ $value }} 次/秒"

      # 订阅者失败率高
      - alert: SubscriberHighFailureRate
        expr: |
          rate(d_harvest_eventbus_failed_total[5m]) /
          rate(d_harvest_eventbus_published_total[5m]) > 0.1
        for: 5m
        labels:
          severity: warning
          component: knowledge_sync_bus
        annotations:
          summary: "订阅者失败率过高"
          description: "失败率: {{ $value | humanizePercentage }}"

      # FactGraph 导入延迟高
      - alert: FactGraphImportSlow
        expr: |
          histogram_quantile(0.95,
            rate(d_harvest_factgraph_subscriber_flush_duration_seconds_bucket[5m])
          ) > 1.0
        for: 10m
        labels:
          severity: warning
          component: factgraph_subscriber
        annotations:
          summary: "FactGraph 导入延迟过高"
          description: "P95 延迟 {{ $value }}s > 1秒"

      # 批次处理失败率高
      - alert: BatchProcessingHighFailureRate
        expr: |
          rate(d_harvest_factgraph_subscriber_errors_total[5m]) /
          rate(d_harvest_factgraph_subscriber_imported_total[5m]) > 0.05
        for: 5m
        labels:
          severity: warning
          component: factgraph_subscriber
        annotations:
          summary: "批处理失败率过高"
          description: "失败率: {{ $value | humanizePercentage }}"
```

### 阶段 4：Grafana 仪表板（优先级：中）

**目标**：创建可视化仪表板

**实现文件**：`organs/D_Harvest/observability/knowledge_sync_dashboard.json`

```json
{
  "dashboard": {
    "title": "SharedBrain Knowledge Sync 监控",
    "panels": [
      {
        "id": 1,
        "title": "EventBus 队列深度",
        "type": "graph",
        "targets": [
          {
            "expr": "d_harvest_eventbus_queue_size",
            "legendFormat": "队列大小"
          }
        ]
      },
      {
        "id": 2,
        "title": "事件发布速率",
        "type": "graph",
        "targets": [
          {
            "expr": "rate(d_harvest_eventbus_published_total[1m])",
            "legendFormat": "发布速率"
          }
        ]
      },
      {
        "id": 3,
        "title": "FactGraph 导入延迟 (P95)",
        "type": "graph",
        "targets": [
          {
            "expr": "histogram_quantile(0.95, rate(d_harvest_factgraph_subscriber_flush_duration_seconds_bucket[5m]))",
            "legendFormat": "P95 延迟"
          }
        ]
      },
      {
        "id": 4,
        "title": "批处理大小分布",
        "type": "heatmap",
        "targets": [
          {
            "expr": "d_harvest_factgraph_subscriber_flush_size_bucket",
            "legendFormat": "{{le}}"
          }
        ]
      },
      {
        "id": 5,
        "title": "错误率概览",
        "type": "stat",
        "targets": [
          {
            "expr": "rate(d_harvest_eventbus_failed_total[5m]) / rate(d_harvest_eventbus_published_total[5m])",
            "legendFormat": "错误率"
          }
        ]
      }
    ]
  }
}
```

---

## 📋 实施清单

### 必需实施（本周完成）

- [ ] **创建 EventBus 指标集成**
  - [ ] `integration/eventbus_metrics.py`
  - [ ] 修改 `sync_event_bus.py` 集成指标发布
  - [ ] 单元测试验证指标正确性

- [ ] **创建 FactGraphSubscriber 指标集成**
  - [ ] `integration/subscribers/subscriber_metrics.py`
  - [ ] 修改 `factgraph_subscriber.py` 集成指标发布
  - [ ] 单元测试验证指标正确性

### 可选实施（2周内完成）

- [ ] **配置 Prometheus 告警**
  - [ ] `monitoring/knowledge_sync_alerts.yml`
  - [ ] 测试告警触发
  - [ ] 配置告警通知渠道

- [ ] **创建 Grafana 仪表板**
  - [ ] `observability/knowledge_sync_dashboard.json`
  - [ ] 导入到 Grafana
  - [ ] 验证可视化效果

---

## 🧪 验证方法

### 1. 本地测试

```bash
# 启动 EventBus
cd /Volumes/Work/Workspace/SharedBrain
python -c "
from organs.D_Harvest.integration.sync_event_bus import get_knowledge_sync_bus
bus = get_knowledge_sync_bus()
bus.start()

# 发布一些事件
import asyncio
async def test():
    for i in range(100):
        await bus.publish_knowledge_created(
            item_id=i,
            uri='test://doc',
            title='Test',
            quality_score=0.8
        )
    stats = bus.get_stats()
    print(f'Stats: {stats}')
    bus.shutdown()

asyncio.run(test())
"

# 检查指标导出
curl http://localhost:9090/metrics | grep d_harvest_eventbus
```

### 2. Prometheus 验证

```bash
# 查询指标
curl 'http://localhost:9090/api/v1/query?query=d_harvest_eventbus_queue_size'

# 查询速率
curl 'http://localhost:9090/api/v1/query?query=rate(d_harvest_eventbus_published_total[1m])'
```

### 3. 告警验证

```bash
# 触发告警（队列满）
python -c "
import asyncio
from organs.D_Harvest.integration.sync_event_bus import get_knowledge_sync_bus

async def test():
    bus = get_knowledge_sync_bus()
    bus.start()

    # 填满队列
    for i in range(1100):  # 超过 MAX_QUEUE_SIZE=1000
        try:
            await bus.publish_knowledge_created(
                item_id=i,
                uri='test://doc',
                title='Test',
                quality_score=0.8
            )
        except Exception as e:
            print(f'Event {i} dropped: {e}')

    stats = bus.get_stats()
    print(f'Dropped: {stats[\"dropped\"]}')
    bus.shutdown()

asyncio.run(test())
"
```

---

## ✅ 验收标准

### 指标完整性

- [x] EventBus 指标已定义
- [x] FactGraphSubscriber 指标已定义
- [ ] 所有指标可通过 Prometheus 查询
- [ ] 指标值正确反映系统状态

### 可观测性

- [ ] Grafana 仪表板显示关键指标
- [ ] 告警规则在异常时触发
- [ ] 告警通知送达运维人员

### 性能影响

- [ ] 指标收集开销 < 1% CPU
- [ ] 内存增长 < 10MB
- [ ] 不影响现有功能

---

## 📌 总结

**核心结论**：SharedBrain 已有完善的监控基础设施，只需将 EventBus 和 FactGraphSubscriber 的指标集成即可。

**建议行动**：
1. ✅ **复用现有基础设施**（HarvestMetricsCollector）
2. 📊 **添加 EventBus 和 Subscriber 指标发布**
3. 🚨 **配置告警规则**（队列积压、事件丢失、失败率）
4. 📈 **创建 Grafana 可视化**

**预期收益**：
- 实时了解知识同步性能
- 及时发现队列积压和事件丢失
- 优化批处理参数有数据支撑

---

**报告生成时间**：2026-03-24
**分析范围**：EventBus、FactGraphSubscriber、监控基础设施
**建议周期**：1周完成核心集成，2周完成告警和可视化
