from __future__ import annotations

"""
---
Type: Core Component
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
Layer: L0
Constraint: "[!!] PROMETHEUS_METRICS_COLLECTION"
Summary: 'MetricsCollector — The metrics collection system of the microkernel'
Tags:
- metrics
- prometheus
- observability
- collection
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Metrics Collector ≡ Module
# 内涵 ≝ {Metrics, Collector}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, MetricsCollector)}
# 功能 ⊢ {Metrics_Collector, Init_Metrics, Validate_Collector}
# =============================================================================
# 📊 MetricsCollector - The metrics collection system
# Purpose: Collect and expose Prometheus metrics for the microkernel
import functools
import logging
import time
from collections.abc import Callable
from types import TracebackType
from typing import Any, ParamSpec, TypeVar, cast

# prometheus_client is an optional dependency — use stubs when unavailable so
# the module can be imported without it (the daemon's /metrics endpoint uses
# bos_daemon/metrics.py which is the authoritative Prometheus exposition path).
try:
    from prometheus_client import Counter, Gauge, Histogram  # type: ignore[import]

    _PROMETHEUS_AVAILABLE = True
except ImportError:  # pragma: no cover
    _PROMETHEUS_AVAILABLE = False

    class _MockMetric:  # type: ignore[no-redef]
        """Stub metric that silently discards all operations."""

        def __init__(self, *args, **kwargs) -> None:
            pass

        def labels(self, **kwargs) -> _MockMetric:
            return self

        def inc(self, amount: float = 1) -> None:
            pass

        def set(self, value: float) -> None:
            pass

        def observe(self, value: float) -> None:
            pass

    class Counter(_MockMetric):  # type: ignore[no-redef]
        pass

    class Gauge(_MockMetric):  # type: ignore[no-redef]
        pass

    class Histogram(_MockMetric):  # type: ignore[no-redef]
        pass


_log = logging.getLogger(__name__)

from nucleus.Z_Microkernel.organs.organ_protocol import IOrgan

# Define Prometheus metrics
# Core system metrics
CORE_REQUESTS = Counter(
    "microkernel_core_requests_total", "Total number of core requests", ["component", "operation"]
)

CORE_LATENCY = Histogram(
    "microkernel_core_latency_seconds",
    "Latency of core operations in seconds",
    ["component"],
    buckets=[0.001, 0.005, 0.01, 0.05, 0.1, 0.5, 1.0, 5.0],
)

CORE_OPERATIONS = Counter(
    "microkernel_core_operations_total", "Total number of operations", ["component", "operation"]
)

HEALTH_STATUS = Gauge(
    "microkernel_health_status", "Health status of the microkernel components", ["component"]
)

# Type variable definition
P = ParamSpec("P")
R = TypeVar("R")


class MetricsCollector(IOrgan):
    """
    The metrics collection system of the microkernel.

    Responsibilities:
    - Collect system metrics
    - Expose metrics to Prometheus
    - Track component performance
    - Monitor system health
    """

    def __init__(self, config: dict[str, Any] | None = None):
        """
        Initialize the MetricsCollector.

        Args:
            config: Optional configuration dictionary
        """
        self.metadata_path = "nucleus/Z-Microkernel/core/metrics_collector.py"
        self.organ_name = "MetricsCollector"
        self.organ_id = f"MC-{id(self):x}"
        self.status = "INITIALIZING"

        # Initialize metrics
        self.config = config or {}

        # Initialize
        self.initialize()

    def initialize(self) -> None:
        """Initialize the metrics collector."""
        self.status = "ACTIVE"
        _log.info("[MetricsCollector] {self.organ_id} initialized")

    def shutdown(self) -> None:
        """Shutdown the metrics collector."""
        self.status = "SHUTDOWN"
        _log.info("[MetricsCollector] {self.organ_id} shutdown")

    def record_operation(self, component: str, operation: str) -> None:
        """Record an operation."""
        CORE_OPERATIONS.labels(component=component, operation=operation).inc()

    def record_request(self, component: str, operation: str) -> None:
        """Record a request."""
        CORE_REQUESTS.labels(component=component, operation=operation).inc()

    def record_latency(self, component: str, duration_seconds: float) -> None:
        """Record latency."""
        CORE_LATENCY.labels(component=component).observe(duration_seconds)

    def update_health_status(self, component: str, status: int) -> None:
        """Update health status."""
        HEALTH_STATUS.labels(component=component).set(status)


def _has_labelnames(metric: object) -> bool:
    label_names = getattr(metric, "_labelnames", ())
    return bool(label_names)


def measure_latency(
    histogram: Histogram,
    label_value: str | None = None,
    label_getter: Callable[P, str] | None = None,
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """
    Decorator to measure function execution time

    Args:
        histogram: Histogram metric to record
        label_value: Fixed label value (mutually exclusive with label_getter)
        label_getter: Function to get label value from function args

    Returns:
        Decorated function
    """

    def decorator(func: Callable[P, R]) -> Callable[P, R]:
        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            start_time = time.perf_counter()
            try:
                return func(*args, **kwargs)
            finally:
                duration = time.perf_counter() - start_time

                # Determine label value
                if label_getter:
                    try:
                        label = label_getter(*args, **kwargs)
                    except (ValueError, AttributeError, TypeError):
                        label = "unknown"
                    if not isinstance(label, str):
                        label = "unknown"
                elif label_value:
                    label = label_value
                else:
                    label = "default"

                # Record metric
                if _has_labelnames(histogram):
                    histogram.labels(label).observe(duration)
                else:
                    histogram.observe(duration)

        return wrapper

    return decorator


def count_requests(
    counter: Counter,
    label_values: dict[str, str] | None = None,
    label_getter: Callable[P, dict[str, str]] | None = None,
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """
    Decorator to count function calls

    Args:
        counter: Counter metric to increment
        label_values: Fixed label values dict
        label_getter: Function to get label values from function args

    Returns:
        Decorated function
    """

    def decorator(func: Callable[P, R]) -> Callable[P, R]:
        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            try:
                return func(*args, **kwargs)
            finally:
                # Determine label values
                if label_getter:
                    try:
                        labels = label_getter(*args, **kwargs)
                    except (ValueError, AttributeError, TypeError):
                        labels = {}
                elif label_values:
                    labels = label_values
                else:
                    labels = {}
                if not isinstance(labels, dict):
                    labels = {}
                labels = cast(
                    dict[str, str],
                    {
                        str(key): str(value)
                        for key, value in labels.items()
                        if isinstance(key, str)
                    },
                )

                # Record metric
                if _has_labelnames(counter):
                    counter.labels(**labels).inc()
                else:
                    counter.inc()

        return wrapper

    return decorator


class LatencyContext:
    """
    Context manager for precise timing control
    """

    def __init__(self, histogram: Histogram, label: str | None = None):
        self.histogram = histogram
        self.label = label
        self.start_time: float | None = None

    def __enter__(self) -> LatencyContext:
        self.start_time = time.perf_counter()
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        if self.start_time is not None:
            duration = time.perf_counter() - self.start_time
            if self.label and _has_labelnames(self.histogram):
                self.histogram.labels(self.label).observe(duration)
            else:
                self.histogram.observe(duration)


def get_metrics_collector(config: dict[str, Any] | None = None) -> MetricsCollector:
    """Get a MetricsCollector instance."""
    return MetricsCollector(config)
