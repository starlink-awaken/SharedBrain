from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Eventbus Metrics ≡ Module
# 内涵 ≝ {Eventbus, Metrics}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, EventbusMetrics)}
# 功能 ⊢ {Eventbus_Metrics, Init_Eventbus, Validate_Metrics}
# =============================================================================

# ---
# domain: D-Harvest
# layer: integration
# status: active
# version: 1.0.0
# ---
"""
EventBus 监控指标集成

将 KnowledgeSyncEventBus 的统计信息暴露到 Prometheus监控系统。
复用 D-Harvest observability 模块的 HarvestMetricsCollector。
"""

import logging
from typing import Any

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

    def __init__(self) -> None:
        self._collector = get_global_collector()
        self._last_stats = {}

    def publish_stats(self, stats: dict[str, Any]) -> None:
        """
        发布 EventBus 统计到监控系统

        Args:
            stats: EventBus.get_stats() 返回的统计字典
        """
        try:
            # 队列深度
            queue_size = stats.get("queue_size", 0)
            self._collector.set(
                self.QUEUE_SIZE,
                float(queue_size),
                labels={"component": "knowledge_sync_bus"}
            )

            # 发布计数（计算增量）
            published = stats.get("published", 0)
            if published > self._last_stats.get("published", 0):
                delta = published - self._last_stats.get("published", 0)
                self._collector.inc(
                    self.PUBLISHED_TOTAL,
                    float(delta),
                    labels={"component": "knowledge_sync_bus"}
                )

            # 投递计数（计算增量）
            delivered = stats.get("delivered", 0)
            if delivered > self._last_stats.get("delivered", 0):
                delta = delivered - self._last_stats.get("delivered", 0)
                self._collector.inc(
                    self.DELIVERED_TOTAL,
                    float(delta),
                    labels={"component": "knowledge_sync_bus"}
                )

            # 失败计数（计算增量）
            failed = stats.get("failed", 0)
            if failed > self._last_stats.get("failed", 0):
                delta = failed - self._last_stats.get("failed", 0)
                self._collector.inc(
                    self.FAILED_TOTAL,
                    float(delta),
                    labels={"component": "knowledge_sync_bus"}
                )

            # 丢弃计数（计算增量）
            dropped = stats.get("dropped", 0)
            if dropped > self._last_stats.get("dropped", 0):
                delta = dropped - self._last_stats.get("dropped", 0)
                self._collector.inc(
                    self.DROPPED_TOTAL,
                    float(delta),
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

        except (AttributeError, OSError, RuntimeError, TypeError, ValueError) as exc:
            # 指标发布失败不应影响主流程
            _log.warning(f"Failed to publish EventBus metrics: {exc}")


# 全局单例
_metrics_publisher: EventBusMetrics | None = None


def get_eventbus_metrics() -> EventBusMetrics:
    """获取 EventBus 指标发布器单例"""
    global _metrics_publisher
    if _metrics_publisher is None:
        _metrics_publisher = EventBusMetrics()
    return _metrics_publisher


__all__ = ["EventBusMetrics", "get_eventbus_metrics"]
