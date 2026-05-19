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
# Prometheus Bridge ≡ Module
# 内涵 ≝ {Prometheus, Bridge}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, PrometheusBridge)}
# 功能 ⊢ {Prometheus_Bridge, Init_Prometheus, Validate_Bridge}
# =============================================================================

"""
---
Type: Organ
Layer: L4
Domain: D-Monitoring
Status: ACTIVE
Updated: 2026-03-26
Authority: 5
Keywords: [prometheus, metrics, observability, bridge, gauges, counters]
---

PrometheusBridge — exposes D-Monitoring metrics in Prometheus text format.

Implementation Status: **PRODUCTION** — this is a fully functional, self-contained
Prometheus metrics exporter. It does NOT require the ``prometheus_client`` library;
it implements the Prometheus text exposition format (v0.0.4) natively using only
stdlib. This avoids an extra dependency while remaining fully compatible with any
Prometheus server that scrapes ``/metrics``.

Architecture::

    ┌─────────────────────────────────────────────────────────────┐
    │  UnifiedMetricsFacade / D-Monitoring components              │
    │  (call set_gauge / increment_counter)                       │
    └──────────────────────┬──────────────────────────────────────┘
                           │
                           ▼
    ┌──────────────────────────────────────────────────────────────┐
    │  PrometheusBridge                                            │
    │  • Thread-safe in-process registry (threading.Lock)         │
    │  • Gauge / Counter registration + mutation                  │
    │  • Secondary emit to daemon MetricsCollector (best-effort)   │
    │  • Prometheus text format exposition                         │
    └──────────────────────┬──────────────────────────────────────┘
                           │
                           ▼
    ┌──────────────────────────────────────────────────────────────┐
    │  HTTP endpoint (e.g. FastAPI / Starlette / Flask)             │
    │  return PlainTextResponse(bridge.expose_metrics())            │
    └──────────────────────────────────────────────────────────────┘

Integration Points::

    1. Instantiate ``PrometheusBridge(namespace="bos")`` to prefix all
       metric names as ``bos_{name}``.
    2. Call ``bridge.register_d_monitoring_metrics()`` to register the
       standard SLO/alert/EU metric set (slo_compliance_pct, alert_count,
       alert_escalation_total, slo_violation_total, eu_consumption_gauge,
       memory_usage_gauge, request_latency_ms, request_throughput,
       cache_hit_ratio).
    3. Wire ``bridge.expose_metrics()`` to an HTTP route ``/metrics``.
    4. The bridge also attempts secondary emission to
       ``nucleus.Z_Microkernel.infrastructure.bos_daemon.metrics.MetricsCollector``
       when available; this is best-effort and never raises.

Usage::

    bridge = PrometheusBridge()
    bridge.register_gauge("d_monitoring_slo_p95_ms", "P95 latency in ms", ["endpoint"])
    bridge.register_counter("d_monitoring_requests_total", "Total requests", ["endpoint", "status"])
    bridge.set_gauge("d_monitoring_slo_p95_ms", 42.5, {"endpoint": "/api/health"})
    metrics_text = bridge.expose_metrics()
    # # HELP d_monitoring_slo_p95_ms P95 latency in ms
    # TYPE d_monitoring_slo_p95_ms gauge
    # d_monitoring_slo_p95_ms{endpoint="/api/health"} 42.5

Future Enhancements (not yet implemented)::

    - HTTP server embedded in the bridge (opt-in, e.g. ``bridge.serve(port=9090)``)
    - Pushgateway support for short-lived job metrics
    - Histogram metric type (for latency percentiles beyond gauge)
    - Automatic label sanitization (replace invalid chars)
"""


import threading
import time
from dataclasses import dataclass, field

_PROMETHEUS_BRIDGE_COLLECTOR_LOAD_ERRORS = (
    AttributeError,
    ImportError,
)
_PROMETHEUS_BRIDGE_EMISSION_ERRORS = (
    AttributeError,
    TypeError,
)
_PROMETHEUS_BRIDGE_SUPPORTED_ERROR_MODULE_PREFIXES = (
    "builtins",
    "organs.D_Monitoring",
)


def _is_supported_prometheus_bridge_error(exc: BaseException) -> bool:
    return type(exc).__module__.startswith(_PROMETHEUS_BRIDGE_SUPPORTED_ERROR_MODULE_PREFIXES)


try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError:  # pragma: no cover

    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, metadata_path: str = "unknown") -> None:
            self.metadata_path = metadata_path


@dataclass
class _MetricSample:
    """A single label-set sample for a metric."""

    labels: dict[str, str]
    value: float
    timestamp: float = field(default_factory=time.time)


@dataclass
class _MetricDescriptor:
    """Descriptor for a registered metric (gauge or counter)."""

    name: str
    help_text: str
    metric_type: str  # "gauge" | "counter"
    label_names: list[str]
    samples: dict[str, _MetricSample] = field(default_factory=dict)

    def _label_key(self, label_values: dict[str, str]) -> str:
        return ",".join(f"{k}={v}" for k, v in sorted(label_values.items()))


class PrometheusBridge(BaseMembrane):
    """In-process Prometheus metrics registry and exposition bridge.

    Provides gauge and counter registration, value setting/incrementing,
    and text-format exposition compatible with the Prometheus scrape protocol.

    Does NOT require ``prometheus_client`` — operates as a pure-Python registry.
    Replace ``expose_metrics()`` with a real HTTP endpoint to integrate with
    a live Prometheus server.

    Args:
        namespace: Optional metric name prefix (e.g. ``"bos"``). When set,
                   all registered metrics are prefixed as ``{namespace}_{name}``.
    """

    def __init__(self, namespace: str = "") -> None:
        super().__init__(metadata_path="organs/D-Monitoring/organs/prometheus_bridge.py")
        self._namespace = namespace
        self._metrics: dict[str, _MetricDescriptor] = {}
        self._lock = threading.Lock()
        self._daemon_collector: object | None = None  # lazy-loaded

    def register_d_monitoring_metrics(self) -> None:
        """Register the standard D-Monitoring metric set.

        Call this after construction to enable SLO/alert/EU metrics.
        Metrics are registered only once per instance.
        """
        metrics = [
            ("slo_compliance_pct", "SLO compliance percentage", "gauge", ["endpoint"]),
            ("alert_count", "Current active alert count", "gauge", ["severity"]),
            (
                "alert_escalation_total",
                "Total alert escalations",
                "counter",
                ["severity", "source"],
            ),
            (
                "slo_violation_total",
                "Total SLO violations",
                "counter",
                ["endpoint", "violation_type"],
            ),
            ("eu_consumption_gauge", "EU token consumption gauge", "gauge", ["agent_id"]),
            ("memory_usage_gauge", "Memory usage gauge in MB", "gauge", ["component"]),
            (
                "request_latency_ms",
                "Request latency in milliseconds",
                "gauge",
                ["endpoint", "status"],
            ),
            ("request_throughput", "Request throughput per second", "gauge", ["endpoint"]),
            ("cache_hit_ratio", "Cache hit ratio", "gauge", ["cache_name"]),
        ]
        for name, help_text, mtype, labels in metrics:
            with self._lock:
                full = self._full_name(name)
                if full in self._metrics:
                    continue
            if mtype == "gauge":
                self.register_gauge(name, help_text, labels)
            else:
                self.register_counter(name, help_text, labels)

    def _get_daemon_collector(self) -> object | None:
        """Lazy-load the daemon MetricsCollector for secondary emission."""
        if self._daemon_collector is not None:
            return self._daemon_collector
        try:
            import importlib

            mod = importlib.import_module("nucleus.Z_Microkernel.infrastructure.bos_daemon.metrics")
            self._daemon_collector = mod.MetricsCollector()
        except _PROMETHEUS_BRIDGE_COLLECTOR_LOAD_ERRORS as exc:
            if not _is_supported_prometheus_bridge_error(exc):
                raise
            self._daemon_collector = None
        return self._daemon_collector

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _full_name(self, name: str) -> str:
        """Return ``namespace_name`` if namespace is set, else ``name``."""
        if self._namespace:
            return f"{self._namespace}_{name}"
        return name

    def _get_or_raise(self, name: str) -> _MetricDescriptor:
        full = self._full_name(name)
        if full not in self._metrics:
            raise KeyError(f"Metric '{full}' is not registered.")
        return self._metrics[full]

    # ------------------------------------------------------------------
    # Public API — registration
    # ------------------------------------------------------------------

    def register_gauge(
        self,
        name: str,
        help_text: str,
        label_names: list[str] | None = None,
    ) -> None:
        """Register a Gauge metric.

        A gauge represents a value that can go up or down (e.g. latency,
        queue depth, memory usage).

        Args:
            name:        Metric name (without namespace prefix).
            help_text:   Human-readable description shown in ``# HELP`` lines.
            label_names: List of label dimension names (default: no labels).

        Raises:
            ValueError: If a metric with the same full name is already registered.
        """
        full = self._full_name(name)
        with self._lock:
            if full in self._metrics:
                raise ValueError(f"Metric '{full}' already registered.")
            self._metrics[full] = _MetricDescriptor(
                name=full,
                help_text=help_text,
                metric_type="gauge",
                label_names=label_names or [],
            )

    def register_counter(
        self,
        name: str,
        help_text: str,
        label_names: list[str] | None = None,
    ) -> None:
        """Register a Counter metric.

        A counter is a cumulative value that only increases (e.g. request count,
        error count). Resets to zero on process restart.

        Args:
            name:        Metric name (without namespace prefix).
            help_text:   Human-readable description.
            label_names: List of label dimension names (default: no labels).

        Raises:
            ValueError: If a metric with the same full name is already registered.
        """
        full = self._full_name(name)
        with self._lock:
            if full in self._metrics:
                raise ValueError(f"Metric '{full}' already registered.")
            self._metrics[full] = _MetricDescriptor(
                name=full,
                help_text=help_text,
                metric_type="counter",
                label_names=label_names or [],
            )

    # ------------------------------------------------------------------
    # Public API — value mutation
    # ------------------------------------------------------------------

    def set_gauge(
        self,
        name: str,
        value: float,
        labels: dict[str, str] | None = None,
    ) -> None:
        """Set a gauge to a specific value.

        Args:
            name:   Metric name (without namespace prefix).
            value:  The value to set.
            labels: Label key-value pairs (must match registered label_names).

        Raises:
            KeyError:  If the metric is not registered.
            TypeError: If the metric is not a gauge.
        """
        desc = self._get_or_raise(name)
        if desc.metric_type != "gauge":
            raise TypeError(f"'{self._full_name(name)}' is a {desc.metric_type}, not a gauge.")
        label_values = labels or {}
        key = desc._label_key(label_values)
        with self._lock:
            desc.samples[key] = _MetricSample(labels=label_values, value=value)
        # Secondary emit to daemon MetricsCollector (best-effort)
        try:
            col = self._get_daemon_collector()
            if col is not None:
                col.set(self._full_name(name), value)  # type: ignore[attr-defined]
        except _PROMETHEUS_BRIDGE_EMISSION_ERRORS as exc:
            if not _is_supported_prometheus_bridge_error(exc):
                raise
            pass

    def increment_counter(
        self,
        name: str,
        amount: float = 1.0,
        labels: dict[str, str] | None = None,
    ) -> None:
        """Increment a counter by *amount*.

        Args:
            name:   Metric name (without namespace prefix).
            amount: Increment amount (default: 1.0, must be ≥ 0).
            labels: Label key-value pairs.

        Raises:
            KeyError:   If the metric is not registered.
            TypeError:  If the metric is not a counter.
            ValueError: If amount < 0.
        """
        if amount < 0:
            raise ValueError(f"Counter increment must be non-negative, got {amount}.")
        desc = self._get_or_raise(name)
        if desc.metric_type != "counter":
            raise TypeError(f"'{self._full_name(name)}' is a {desc.metric_type}, not a counter.")
        label_values = labels or {}
        key = desc._label_key(label_values)
        with self._lock:
            existing = desc.samples.get(key)
            prev = existing.value if existing else 0.0
            desc.samples[key] = _MetricSample(labels=label_values, value=prev + amount)
        # Secondary emit to daemon MetricsCollector (best-effort)
        try:
            col = self._get_daemon_collector()
            if col is not None:
                col.inc(self._full_name(name), amount)  # type: ignore[attr-defined]
        except _PROMETHEUS_BRIDGE_EMISSION_ERRORS as exc:
            if not _is_supported_prometheus_bridge_error(exc):
                raise
            pass

    # ------------------------------------------------------------------
    # Public API — exposition
    # ------------------------------------------------------------------

    def expose_metrics(self) -> str:
        """Render all registered metrics in Prometheus text exposition format.

        Returns the standard ``# HELP``, ``# TYPE``, and metric lines that a
        Prometheus scraper expects.  Can be served directly over HTTP on
        ``/metrics``.

        Returns:
            Multi-line string in Prometheus text format (version 0.0.4).
        """
        lines: list[str] = []
        with self._lock:
            metrics_snapshot = dict(self._metrics)

        for full_name, desc in sorted(metrics_snapshot.items()):
            lines.append(f"# HELP {full_name} {desc.help_text}")
            lines.append(f"# TYPE {full_name} {desc.metric_type}")

            if not desc.samples:
                # Emit a zero-value line so the metric appears in output
                lines.append(f"{full_name} 0")
            else:
                for sample in desc.samples.values():
                    if sample.labels:
                        label_str = ",".join(f'{k}="{v}"' for k, v in sorted(sample.labels.items()))
                        lines.append(f"{full_name}{{{label_str}}} {sample.value}")
                    else:
                        lines.append(f"{full_name} {sample.value}")

        return "\n".join(lines) + "\n" if lines else ""

    # ------------------------------------------------------------------
    # Convenience: list registered metrics
    # ------------------------------------------------------------------

    def list_metrics(self) -> list[str]:
        """Return sorted list of all registered metric full names."""
        with self._lock:
            return sorted(self._metrics.keys())

    def reset(self) -> None:
        """Clear all registered metrics (useful for testing)."""
        with self._lock:
            self._metrics.clear()
