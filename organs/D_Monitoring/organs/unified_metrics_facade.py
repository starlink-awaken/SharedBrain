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
# Unified Metrics Facade ≡ Module
# 内涵 ≝ {Unified, Metrics, Facade}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, UnifiedMetricsFacade)}
# 功能 ⊢ {Unified_Metrics, Metrics_Facade, Facade_Init}
# =============================================================================

"""
---
domain: D-Monitoring
layer: organ
status: active
Version: 1.0.0
Owner: '@Copilot'
Summary: UnifiedMetricsFacade - bridges D-Harvest and D-Monitoring observability stacks.
---

统一指标门面 - 合并 D-Harvest HarvestMetricsCollector 和 D-Monitoring
MetricsCollector/GrafanaExporter 的指标输出，对外提供单一 /metrics HTTP 端点。
"""


import logging
import threading
from typing import Any

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

_log = logging.getLogger(__name__)

__all__ = ["UnifiedMetricsFacade"]


class UnifiedMetricsFacade(BaseMembrane):
    """
    统一指标门面

    合并三个指标来源:
    1. D-Monitoring.MetricsCollector  — trace/P50-P99/SQLite
    2. D-Monitoring.GrafanaExporter   — Prometheus registry (bos_*) + polling
    3. D-Harvest.HarvestMetricsCollector — domain metrics (harvest_*/scheduler_*)

    提供单一 get_all_metrics() 方法返回 Prometheus text 格式字符串，
    供 PrometheusServer / unified HTTP endpoint 使用。
    """

    _instance: UnifiedMetricsFacade | None = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        super().__init__(metadata_path="organs/D-Monitoring/organs/unified_metrics_facade.py")
        self._monitoring_metrics: MetricsCollector | None = None  # type: ignore[name-defined]
        self._grafana_exporter: GrafanaExporter | None = None  # type: ignore[name-defined]
        self._harvest_collector: HarvestMetricsCollector | None = None  # type: ignore[name-defined]
        self._initialized = False

    @classmethod
    def get_instance(cls) -> UnifiedMetricsFacade:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    # ------------------------------------------------------------------
    # Lazy source binding
    # ------------------------------------------------------------------

    def _ensure_init(self) -> None:
        if self._initialized:
            return
        self._initialized = True

        # 1. D-Monitoring MetricsCollector
        try:
            from organs.D_Monitoring.organs.exporters.metrics_collector import MetricsCollector
            self._monitoring_metrics = MetricsCollector()
            _log.debug("[UnifiedMetricsFacade] Bound D-Monitoring MetricsCollector")
        except (AttributeError, ImportError, ModuleNotFoundError, OSError, RuntimeError, TypeError, ValueError) as e:
            _log.warning("[UnifiedMetricsFacade] Could not bind MetricsCollector: %s", e)

        # 2. D-Monitoring GrafanaExporter
        try:
            from organs.D_Monitoring.organs.exporters.grafana_exporter import GrafanaExporter
            self._grafana_exporter = GrafanaExporter.get_instance()
            _log.debug("[UnifiedMetricsFacade] Bound GrafanaExporter")
        except (AttributeError, ImportError, ModuleNotFoundError, OSError, RuntimeError, TypeError, ValueError) as e:
            _log.warning("[UnifiedMetricsFacade] Could not bind GrafanaExporter: %s", e)

        # 3. D-Harvest HarvestMetricsCollector
        try:
            from organs.D_Harvest.observability import get_global_collector
            self._harvest_collector = get_global_collector()
            _log.debug("[UnifiedMetricsFacade] Bound D-Harvest HarvestMetricsCollector")
        except (AttributeError, ImportError, ModuleNotFoundError, OSError, RuntimeError, TypeError, ValueError) as e:
            _log.warning("[UnifiedMetricsFacade] Could not bind HarvestMetricsCollector: %s", e)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def get_all_metrics(self) -> str:
        """
        返回合并后的 Prometheus text 格式指标。

        合并顺序:
        1. D-Monitoring MetricsCollector (in-process counters/gauges)
        2. D-Harvest HarvestMetricsCollector (domain-specific histograms/counters/gauges)
        3. 系统基础指标 (uptime, process metrics)
        """
        self._ensure_init()
        lines: list[str] = []

        # 1. D-Monitoring MetricsCollector — RPC/agent/P99 metrics
        if self._monitoring_metrics is not None:
            try:
                text = self._monitoring_metrics.get_prometheus_text()
                if text:
                    lines.append(text)
            except (AttributeError, OSError, RuntimeError, TypeError, ValueError) as e:
                _log.debug("[UnifiedMetricsFacade] MetricsCollector text failed: %s", e)

        # 2. D-Harvest HarvestMetricsCollector — harvest/scheduler/quality/storage
        if self._harvest_collector is not None:
            try:
                text = self._harvest_collector.export_prometheus()
                if text:
                    lines.append(text)
            except (AttributeError, OSError, RuntimeError, TypeError, ValueError) as e:
                _log.debug("[UnifiedMetricsFacade] HarvestMetricsCollector text failed: %s", e)

        # 3. GrafanaExporter extra gauges (tasks pending/running from polling)
        if self._grafana_exporter is not None:
            try:
                # Forward task metrics that GrafanaExporter polls
                exporter = self._grafana_exporter
                extra_lines = [
                    "# HELP bos_tasks_pending_unified Pending tasks (unified)",
                    "# TYPE bos_tasks_pending_unified gauge",
                    f"bos_tasks_pending_unified {getattr(exporter, 'metric_tasks_pending', None) and getattr(exporter.metric_tasks_pending, '_value', 0) or 0}",
                    "# HELP bos_tasks_running_unified Running tasks (unified)",
                    "# TYPE bos_tasks_running_unified gauge",
                    f"bos_tasks_running_unified {getattr(exporter, 'metric_tasks_running', None) and getattr(exporter.metric_tasks_running, '_value', 0) or 0}",
                ]
                lines.append("\n".join(extra_lines))
            except (AttributeError, OSError, RuntimeError, TypeError, ValueError) as e:
                _log.debug("[UnifiedMetricsFacade] GrafanaExporter extra failed: %s", e)

        return "\n".join(lines)

    def record_trace(
        self,
        endpoint: str,
        latency_ms: float,
        success: bool = True,
        domain: str | None = None,  # noqa: ARG002
    ) -> None:
        """快捷方法：向 D-Monitoring MetricsCollector 记录一条 trace。"""
        self._ensure_init()
        if self._monitoring_metrics is not None:
            try:
                self._monitoring_metrics.record(endpoint, latency_ms, success)
            except (AttributeError, OSError, RuntimeError, TypeError, ValueError) as e:
                _log.debug("[UnifiedMetricsFacade] record_trace failed: %s", e)

    def record_harvest(self, metric_name: str, value: float, labels: dict[str, str] | None = None) -> None:
        """快捷方法：向 D-Harvest HarvestMetricsCollector 记录一条指标。"""
        self._ensure_init()
        if self._harvest_collector is not None:
            try:
                self._harvest_collector.set(metric_name, value, labels)
            except (AttributeError, OSError, RuntimeError, TypeError, ValueError) as e:
                _log.debug("[UnifiedMetricsFacade] record_harvest failed: %s", e)

    def get_stats(self, endpoint: str, window_minutes: int = 5) -> object:
        """代理 D-Monitoring MetricsCollector.get_stats()。"""
        self._ensure_init()
        if self._monitoring_metrics is not None:
            return self._monitoring_metrics.get_stats(endpoint, window_minutes)
        return None

    def get_summary(self) -> dict[str, Any]:
        """返回统一监控摘要。"""
        self._ensure_init()
        summary: dict[str, Any] = {
            "sources": [],
        }
        if self._monitoring_metrics is not None:
            summary["sources"].append("D-Monitoring.MetricsCollector")
        if self._grafana_exporter is not None:
            summary["sources"].append("D-Monitoring.GrafanaExporter")
        if self._harvest_collector is not None:
            summary["sources"].append("D-Harvest.HarvestMetricsCollector")
        return summary
