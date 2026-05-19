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
# Metric Forwarder ≡ Module
# 内涵 ≝ {Metric, Forwarder}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, MetricForwarder)}
# 功能 ⊢ {Metric_Forwarder, Init_Metric, Validate_Forwarder}
# =============================================================================

"""
---
domain: D-Monitoring
layer: organ
status: active
Version: 1.0.0
Owner: '@Copilot'
Summary: MetricForwarder - subscribes to METRIC_RECORDED and forwards to GrafanaExporter.
---

指标转发器 - 订阅 METRIC_RECORDED 事件并转发到 Prometheus/GrafanaExporter
"""


import logging
from typing import Any

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
from nucleus.Z_Microkernel.organs.event_bus import (
    BosEvent,
    EventBus,
    EventType,
)
from organs.D_Monitoring.organs.exporters.grafana_exporter import GrafanaExporter

_log = logging.getLogger(__name__)

__all__ = ["MetricForwarder"]


class MetricForwarder(BaseMembrane):
    """指标转发器 - 订阅 METRIC_RECORDED 并转发到 Prometheus"""

    _instance: MetricForwarder | None = None

    def __init__(self) -> None:
        super().__init__(metadata_path="organs/D-Monitoring/organs/metric_forwarder.py")
        self._forwarded_count: int = 0
        self._failed_count: int = 0
        self._setup_subscriptions()

    @classmethod
    def get_instance(cls) -> MetricForwarder:
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def _setup_subscriptions(self) -> None:
        """订阅指标记录事件"""
        event_bus = EventBus()
        event_bus.subscribe(
            EventType.METRIC_RECORDED,
            self._on_metric_recorded,
        )
        _log.info("[MetricForwarder] Subscribed to METRIC_RECORDED events")

    def _on_metric_recorded(self, event: BosEvent) -> None:
        """处理指标记录事件 - 转发到 GrafanaExporter"""
        metric_name = event.payload.get("name")
        metric_value = event.payload.get("value")
        metric_labels = event.payload.get("labels", {})
        metric_type = event.payload.get("type", "gauge")

        if metric_name is None:
            _log.debug("[MetricForwarder] METRIC_RECORDED missing metric name")
            return

        try:
            exporter = GrafanaExporter.get_instance()

            # 规范化指标名：替换.为_
            metric_attr = f"metric_{metric_name.replace('.', '_')}"
            if not hasattr(exporter, metric_attr):
                if metric_name.startswith("bos_"):
                    self._forward_dynamic_gauge(exporter, metric_name, metric_value, metric_labels)
                return

            metric = getattr(exporter, metric_attr)
            if metric_type == "counter":
                if hasattr(metric, "inc"):
                    metric.inc(metric_value or 1)
            elif metric_type == "histogram":
                if hasattr(metric, "observe"):
                    metric.observe(metric_value or 0)
            else:  # gauge
                if labels := metric_labels:
                    metric = metric.labels(**labels)
                if hasattr(metric, "set"):
                    metric.set(metric_value or 0)

            self._forwarded_count += 1
            _log.debug(
                "[MetricForwarder] Forwarded metric: %s=%s (type=%s)",
                metric_name,
                metric_value,
                metric_type,
            )
        except (AttributeError, OSError, RuntimeError, TypeError, ValueError) as e:
            self._failed_count += 1
            _log.error("[MetricForwarder] Failed to forward metric: %s", e)

    def _forward_dynamic_gauge(
        self,
        exporter: GrafanaExporter,
        metric_name: str,
        value: float,
        labels: dict[str, str],
    ) -> None:
        """转发动态 gauge 指标到 exporter"""
        try:
            if hasattr(exporter, "metric_domain_health"):
                # 复用现有的 health gauge 作为回退
                if labels.get("domain"):
                    exporter.metric_domain_health.labels(domain=labels["domain"]).set(value)
        except (AttributeError, OSError, RuntimeError, TypeError, ValueError) as e:
            _log.debug("[MetricForwarder] Dynamic gauge fallback failed: %s", e)

    def get_forwarder_stats(self) -> dict[str, Any]:
        """获取转发统计"""
        return {
            "forwarded_count": self._forwarded_count,
            "failed_count": self._failed_count,
        }
