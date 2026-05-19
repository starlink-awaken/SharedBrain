from __future__ import annotations

"""
---
domain: D-Monitoring
layer: organ
status: active
Version: 1.1.0
Summary: "Prometheus Metrics Exporter - Full Domain Mapping (RFC-035)."
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Grafana Exporter ≡ Module
# 内涵 ≝ {Grafana, Exporter}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, GrafanaExporter)}
# 功能 ⊢ {Grafana_Exporter, Init_Grafana, Validate_Exporter}
# =============================================================================



import importlib
import json
import logging
import threading
import time

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
from organs.D_Monitoring.organs.system_status import collect_system_status

_log = logging.getLogger(__name__)

_DEFAULT_DASHBOARD_TITLE = "B-OS Monitoring Overview"

try:
    from prometheus_client import CollectorRegistry, Counter, Gauge, Histogram, start_http_server

    _PROMETHEUS_AVAILABLE = True
    _PROMETHEUS_IMPORT_ERROR: ImportError | None = None
except ImportError as exc:
    _PROMETHEUS_AVAILABLE = False
    _PROMETHEUS_IMPORT_ERROR = exc

    class _NoOpMetric:
        def __init__(
            self,
            name: str,
            documentation: str,
            label_names: list[str] | None = None,
            registry: object | None = None,
            **_: object,
        ) -> None:
            self.name = name
            self.documentation = documentation
            self.label_names = list(label_names or [])
            self.registry = registry
            self._value = 0.0
            self._children: dict[tuple[tuple[str, str], ...], _NoOpMetric] = {}

        def labels(self, **labels: object) -> _NoOpMetric:
            key = tuple(sorted((key, str(value)) for key, value in labels.items()))
            child = self._children.get(key)
            if child is None:
                child = _NoOpMetric(self.name, self.documentation, self.label_names)
                self._children[key] = child
            return child

        def set(self, value: float) -> None:
            self._value = float(value)

        def inc(self, amount: float = 1.0) -> None:
            self._value += float(amount)

        def observe(self, value: float) -> None:
            self._value = float(value)

    Counter = Gauge = Histogram = _NoOpMetric

    class CollectorRegistry:  # type: ignore[no-redef]
        def __init__(self, *args: object, **kwargs: object) -> None:
            pass

    def start_http_server(_port: int, *args: object, **kwargs: object) -> None:
        raise RuntimeError(f"prometheus_client unavailable: {_PROMETHEUS_IMPORT_ERROR}")


class GrafanaExporter(BaseMembrane):
    """
    [RFC-034/035] 暴露 Prometheus 兼容的指标用于大屏监控。
    """

    _instance = None

    def __init__(
        self,
        port: int = 9090,
        dashboard_title: str = _DEFAULT_DASHBOARD_TITLE,
    ) -> None:
        super().__init__(metadata_path="organs/D-Monitoring/organs/grafana_exporter.py")
        self.port = port
        self.dashboard_title = dashboard_title
        self._running = False
        self._thread: threading.Thread | None = None
        self._registry = CollectorRegistry()

        # 1. 经济脉搏 (Economic Pulse)
        self.metric_eu_reserve = Gauge(
            "bos_eu_reserve_total",
            "Total EU reserved in AMM pool",
            registry=self._registry,
        )
        self.metric_token_reserve = Gauge(
            "bos_token_reserve_total",
            "Total Tokens reserved in AMM pool",
            registry=self._registry,
        )
        self.metric_swap_count = Counter(
            "bos_amm_swaps_total",
            "Total number of swaps executed",
            registry=self._registry,
        )

        # 2. 执行矩阵 (Execution Matrix)
        self.metric_tasks_pending = Gauge(
            "bos_tasks_pending",
            "Number of pending tasks",
            registry=self._registry,
        )
        self.metric_tasks_running = Gauge(
            "bos_tasks_running",
            "Number of running tasks",
            registry=self._registry,
        )
        self.metric_tasks_completed = Counter(
            "bos_tasks_completed_total",
            "Total completed tasks",
            registry=self._registry,
        )

        # 3. 突触活跃度 (Synapse Activity)
        self.metric_synapse_hits = Counter(
            "bos_synapse_cache_hits_total",
            "Association engine cache hits",
            registry=self._registry,
        )
        self.metric_synapse_misses = Counter(
            "bos_synapse_cache_misses_total",
            "Association engine cache misses",
            registry=self._registry,
        )
        self.metric_rerank_duration = Histogram(
            "bos_rerank_duration_seconds",
            "Time spent on semantic reranking",
            registry=self._registry,
        )

        # 4. 全域稳态 (Domain Vitality)
        self.metric_domain_maturity = Gauge(
            "bos_domain_maturity_pct",
            "Maturity percentage of each domain",
            ["domain"],
            registry=self._registry,
        )
        self.metric_domain_health = Gauge(
            "bos_domain_health_status",
            "1 for healthy, 0 for degraded",
            ["domain"],
            registry=self._registry,
        )

    @classmethod
    def get_instance(
        cls,
        port: int = 9090,
        dashboard_title: str = _DEFAULT_DASHBOARD_TITLE,
    ) -> GrafanaExporter:
        if cls._instance is None:
            cls._instance = cls(port=port, dashboard_title=dashboard_title)
        return cls._instance

    def start(self) -> None:
        """启动独立的 Prometheus HTTP Server。"""
        if self._running:
            return

        if not _PROMETHEUS_AVAILABLE:
            _log.warning(
                "⚠️ [GrafanaExporter] prometheus_client unavailable; metrics server disabled: %s",
                _PROMETHEUS_IMPORT_ERROR,
            )
            return

        try:
            start_http_server(self.port, registry=self._registry)
            self._running = True

            # 启动一个后台线程定期轮询状态并更新 Gauges
            self._thread = threading.Thread(target=self._poll_metrics, daemon=True)
            self._thread.start()

            _log.info(f"📊 [GrafanaExporter] Prometheus metrics server started on port {self.port}")
        except (OSError, RuntimeError) as e:
            _log.error(f"❌ [GrafanaExporter] Failed to start metrics server: {e}")

    def _poll_metrics(self) -> None:
        """轮询底层的存储和引擎，同步到 Prometheus。"""
        while self._running:
            try:
                # 采样全域成熟度与健康度 (RFC-034/035)
                try:
                    status = collect_system_status(verbose=False)
                    for domain in status.get("domains", []):
                        name = domain["name"]
                        self.metric_domain_maturity.labels(domain=name).set(domain["maturity_pct"])
                        self.metric_domain_health.labels(domain=name).set(
                            1 if domain["maturity_pct"] >= 80 else 0
                        )
                except (ImportError, KeyError, OSError, RuntimeError, TypeError, ValueError):
                    pass

                # 同步执行域指标
                try:
                    task_store_mod = importlib.import_module(
                        "organs.D_Execution.organs.engine.task_store"
                    )
                    TaskStore = task_store_mod.TaskStore
                    TaskState = task_store_mod.TaskState
                    store = TaskStore()
                    self.metric_tasks_pending.set(store.count_by_state(TaskState.pending))
                    self.metric_tasks_running.set(store.count_by_state(TaskState.running))
                except (ImportError, ModuleNotFoundError, AttributeError):
                    pass

                # 同步经济域指标
                try:
                    amm_mod = importlib.import_module("organs.D_Economy.organs.amm_controller")
                    AMMController = amm_mod.AMMController
                    amm = AMMController()
                    self.metric_eu_reserve.set(amm.rep_pool.reserve_eu)
                    self.metric_token_reserve.set(amm.rep_pool.reserve_token)
                except (ImportError, ModuleNotFoundError, AttributeError):
                    pass

            except (ImportError, OSError, RuntimeError) as e:
                _log.debug(f"[GrafanaExporter] Poll error: {e}")

            time.sleep(5.0)

    def export(self) -> dict[str, Any]:
        """[RFC-035] Export Grafana dashboard JSON as a Python dict."""
        datasource = {
            "type": "prometheus",
            "uid": "${DS_PROMETHEUS}",
        }
        panel_specs = [
            ("EU Reserve", "stat", "bos_eu_reserve_total"),
            ("Token Reserve", "stat", "bos_token_reserve_total"),
            ("AMM Swaps", "timeseries", "rate(bos_amm_swaps_total[5m])"),
            ("Tasks Pending", "timeseries", "bos_tasks_pending"),
            ("Tasks Running", "timeseries", "bos_tasks_running"),
            ("Tasks Completed", "timeseries", "rate(bos_tasks_completed_total[5m])"),
            ("Domain Maturity", "bargauge", "bos_domain_maturity_pct"),
            ("Domain Health", "state-timeline", "bos_domain_health_status"),
            ("Synapse Cache Hits", "timeseries", "rate(bos_synapse_cache_hits_total[5m])"),
            ("Synapse Cache Misses", "timeseries", "rate(bos_synapse_cache_misses_total[5m])"),
            ("Rerank Duration", "timeseries", "histogram_quantile(0.95, bos_rerank_duration_seconds)"),
        ]
        panels = [
            {
                "id": index,
                "title": title,
                "type": panel_type,
                "datasource": datasource,
                "gridPos": {
                    "h": 8,
                    "w": 8,
                    "x": ((index - 1) % 3) * 8,
                    "y": ((index - 1) // 3) * 8,
                },
                "targets": [
                    {
                        "expr": expr,
                        "legendFormat": title,
                        "refId": chr(64 + index),
                    }
                ],
            }
            for index, (title, panel_type, expr) in enumerate(panel_specs, start=1)
        ]
        return {
            "title": self.dashboard_title,
            "schemaVersion": 38,
            "version": 1,
            "editable": True,
            "refresh": "10s",
            "timezone": "browser",
            "graphTooltip": 0,
            "tags": ["bos", "monitoring", "grafana"],
            "panels": panels,
            "templating": {
                "list": [
                    {
                        "name": "DS_PROMETHEUS",
                        "type": "datasource",
                        "label": "Prometheus",
                        "query": "prometheus",
                        "refresh": 1,
                        "current": {
                            "selected": True,
                            "text": "Prometheus",
                            "value": "Prometheus",
                        },
                    }
                ]
            },
            "annotations": {"list": []},
            "time": {"from": "now-6h", "to": "now"},
        }

    def export_json(self, indent: int = 2) -> str:
        """[RFC-035] Export Grafana dashboard JSON as a string."""
        return json.dumps(self.export(), indent=indent)
