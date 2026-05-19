from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Layer: L3
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# HarnessMetrics ≡ Observable_Component
# 内涵 ≝ {Prometheus_Metrics, Performance_Tracking, System_Observability}
# 外延 ≝ {m | m ∈ Z-Microkernel ∧ measures(m, SystemPerformance)}
# 功能 ⊢ {CollectMetrics, TrackLatency, CountEvents, GaugeResources}
# =============================================================================

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-ST01-04_membrane_specification.md
Layer: L3
Constraint: "[!!] METRICS_COMPONENT_FOR_OBSERVABILITY"
Summary: "Prometheus指标收集器，用于Harness系统的可观测性"
Tags:
- metrics
- prometheus
- observability
- harness
---
"""
# 📊 B-OS Harness 指标收集器 (Harness Metrics Collector v1.0.0)
# 目的: 提供Prometheus格式的系统指标收集，支持延迟、计数器和仪表盘

import functools
import logging
import time
from collections.abc import Callable
from types import TracebackType
from typing import ParamSpec, TypeVar

_log = logging.getLogger(__name__)
# 尝试导入 prometheus_client，如果失败则使用模拟对象


# 尝试导入 prometheus_client，如果失败则使用模拟对象
try:
    from prometheus_client import Counter, Gauge, Histogram

    PROMETHEUS_AVAILABLE = True
except ImportError:
    PROMETHEUS_AVAILABLE = False

    # 模拟指标类，用于 prometheus_client 不可用时
    class _MockMetric:
        def __init__(self, *args: object, **kwargs: object) -> None:
            pass

        def inc(self, *args: object, **kwargs: object) -> None:
            pass

        def observe(self, *args: object, **kwargs: object) -> None:
            pass

        def set(self, *args: object, **kwargs: object) -> None:
            pass

        def labels(self, *args: object, **kwargs: object) -> _MockMetric:
            return self

        def time(self) -> _NullContextManager:
            return _NullContextManager()

    class _NullContextManager:
        def __enter__(self) -> _NullContextManager:
            return self

        def __exit__(self, *args: object) -> None:
            pass

    class Counter(_MockMetric):
        pass

    class Histogram(_MockMetric):
        pass

    class Gauge(_MockMetric):
        pass

# =============================================================================
# 1. Prometheus 指标定义
# =============================================================================

# Reshaper 相关指标
RESHAPER_REQUESTS = Counter(
    "harness_reshaper_requests_total",
    "Total number of reshaper requests",
    ["strategy", "source_type"],
)

RESHAPER_LATENCY = Histogram(
    "harness_reshaper_latency_seconds",
    "Latency of reshaper operations in seconds",
    ["strategy"],
    buckets=[0.001, 0.005, 0.01, 0.05, 0.1, 0.5, 1.0, 5.0],
)

RESHAPER_TOKENS_SAVED = Counter(
    "harness_reshaper_tokens_saved_total", "Total number of tokens saved by reshaper"
)

# Snapshot 相关指标
SNAPSHOT_DURATION = Histogram(
    "harness_snapshot_duration_seconds",
    "Duration of snapshot operations in seconds",
    ["storage_type"],
    buckets=[0.001, 0.005, 0.01, 0.05, 0.1, 0.5, 1.0, 5.0],
)

SNAPSHOT_TOTAL = Gauge("harness_snapshot_total", "Total number of snapshots currently stored")

# Rollback 相关指标
ROLLBACK_TOTAL = Counter(
    "harness_rollback_total", "Total number of rollback operations", ["trigger", "agent_id"]
)

# Arena 相关指标
ARENA_TEST_DURATION = Histogram(
    "harness_arena_test_duration_seconds",
    "Duration of arena test executions in seconds",
    buckets=[0.01, 0.05, 0.1, 0.5, 1.0, 5.0, 10.0, 30.0, 60.0],
)

# =============================================================================
# 2. 类型变量定义
# =============================================================================

P = ParamSpec("P")
R = TypeVar("R")


# =============================================================================
# 3. 装饰器实现
# =============================================================================


def measure_latency(
    histogram: Histogram,
    label_value: str | None = None,
    label_getter: Callable[..., str] | None = None,
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """
    测量函数执行时间的装饰器

    Args:
        histogram: 要记录的Histogram指标
        label_value: 固定的标签值（与label_getter互斥）
        label_getter: 从函数参数获取标签值的函数

    Returns:
        装饰后的函数

    Example:
        @measure_latency(RESHAPER_LATENCY, label_value="compact")
        def reshape_compact(data):
            return process(data)

        @measure_latency(SNAPSHOT_DURATION, label_getter=lambda *args, **kwargs: kwargs.get("storage_type", "default"))
        def create_snapshot(data, storage_type="memory"):
            return snapshot(data)
    """

    def decorator(func: Callable[P, R]) -> Callable[P, R]:
        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            start_time = time.perf_counter()
            try:
                return func(*args, **kwargs)
            finally:
                duration = time.perf_counter() - start_time

                # 确定标签值
                if label_getter:
                    try:
                        label = label_getter(*args, **kwargs)
                    except (ValueError, AttributeError, TypeError):
                        label = "unknown"
                elif label_value:
                    label = label_value
                else:
                    label = "default"

                # 记录指标
                if histogram._labelnames:
                    histogram.labels(label).observe(duration)
                else:
                    histogram.observe(duration)

        return wrapper

    return decorator


def count_requests(
    counter: Counter,
    label_values: dict[str, object] | None = None,
    label_getter: Callable[..., dict[str, object]] | None = None,
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """
    计数函数调用次数的装饰器

    Args:
        counter: 要增加的Counter指标
        label_values: 固定的标签值字典
        label_getter: 从函数参数获取标签值的函数

    Returns:
        装饰后的函数

    Example:
        @count_requests(RESHAPER_REQUESTS, label_values={"strategy": "compact", "source_type": "json"})
        def reshape_data(data):
            return process(data)

        @count_requests(RESHAPER_REQUESTS, label_getter=lambda *args, **kwargs: {
            "strategy": kwargs.get("strategy", "default"),
            "source_type": type(args[0]).__name__ if args else "unknown"
        })
        def reshape_dynamic(data, strategy="default"):
            return process(data, strategy)
    """

    def decorator(func: Callable[P, R]) -> Callable[P, R]:
        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            try:
                return func(*args, **kwargs)
            finally:
                # 确定标签值
                if label_getter:
                    try:
                        labels = label_getter(*args, **kwargs)
                    except (ValueError, AttributeError, TypeError):
                        labels = {}
                elif label_values:
                    labels = label_values
                else:
                    labels = {}

                # 记录指标
                if counter._labelnames:
                    counter.labels(**labels).inc()
                else:
                    counter.inc()

        return wrapper

    return decorator


# =============================================================================
# 4. 便捷函数
# =============================================================================


def record_reshaper_request(strategy: str, source_type: str) -> None:
    """记录reshaper请求"""
    RESHAPER_REQUESTS.labels(strategy=strategy, source_type=source_type).inc()


def record_reshaper_latency(strategy: str, duration_seconds: float) -> None:
    """记录reshaper延迟"""
    RESHAPER_LATENCY.labels(strategy=strategy).observe(duration_seconds)


def record_tokens_saved(tokens: int) -> None:
    """记录节省的token数量"""
    RESHAPER_TOKENS_SAVED.inc(tokens)


def record_snapshot_duration(storage_type: str, duration_seconds: float) -> None:
    """记录snapshot持续时间"""
    SNAPSHOT_DURATION.labels(storage_type=storage_type).observe(duration_seconds)


def update_snapshot_total(count: int) -> None:
    """更新snapshot总数"""
    SNAPSHOT_TOTAL.set(count)


def increment_snapshot_total(delta: int = 1) -> None:
    """增加snapshot计数"""
    SNAPSHOT_TOTAL.inc(delta)


def decrement_snapshot_total(delta: int = 1) -> None:
    """减少snapshot计数"""
    SNAPSHOT_TOTAL.dec(delta)


def record_rollback(trigger: str, agent_id: str) -> None:
    """记录rollback操作"""
    ROLLBACK_TOTAL.labels(trigger=trigger, agent_id=agent_id).inc()


def record_arena_test_duration(duration_seconds: float) -> None:
    """记录arena测试持续时间"""
    ARENA_TEST_DURATION.observe(duration_seconds)


# =============================================================================
# 5. 上下文管理器（用于更灵活的计时）
# =============================================================================


class LatencyContext:
    """
    用于精确控制计时范围的上下文管理器

    Example:
        with LatencyContext(RESHAPER_LATENCY, "compact"):
            result = perform_reshape()
    """

    def __init__(self, histogram: Histogram, label: str | None = None) -> None:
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
        del exc_type, exc_val, exc_tb
        if self.start_time is not None:
            duration = time.perf_counter() - self.start_time
            if self.label and self.histogram._labelnames:
                self.histogram.labels(self.label).observe(duration)
            else:
                self.histogram.observe(duration)


# =============================================================================
# 6. HarnessMetrics 类 (高级接口)
# =============================================================================


class HarnessMetrics:
    """
    Harness 系统指标收集器的高级接口

    提供面向对象的方式来记录各种系统指标
    """

    def __init__(self, namespace: str = "harness") -> None:
        """
        初始化 HarnessMetrics

        Args:
            namespace: 指标命名空间前缀
        """
        self.namespace = namespace
        self._tool_calls: list[dict[str, str | float]] = []

    def record_tool_call(
        self,
        tool_id: str,
        action: str,
        status: str,
        latency_ms: float,
    ) -> None:
        """
        记录工具调用指标

        Args:
            tool_id: 工具ID
            action: 动作名称
            status: 调用状态
            latency_ms: 延迟(毫秒)
        """
        # 记录到内存列表
        self._tool_calls.append(
            {
                "tool_id": tool_id,
                "action": action,
                "status": status,
                "latency_ms": latency_ms,
            }
        )

        # 记录到 Prometheus 指标(如果可用)
        RESHAPER_REQUESTS.labels(
            strategy=action or "unknown", source_type=tool_id or "unknown"
        ).inc()

    def record_latency(self, operation: str, duration_seconds: float) -> None:
        """
        记录操作延迟

        Args:
            operation: 操作类型
            duration_seconds: 持续时间(秒)
        """
        RESHAPER_LATENCY.labels(strategy=operation).observe(duration_seconds)

    def get_stats(self) -> dict[str, int | float]:
        """获取当前指标统计"""
        return {
            "tool_calls_count": len(self._tool_calls),
            "avg_latency_ms": sum(c["latency_ms"] for c in self._tool_calls)
            / max(1, len(self._tool_calls)),
        }


# =============================================================================
# 7. 导出清单
# =============================================================================

__all__ = [
    # 指标定义
    "RESHAPER_REQUESTS",
    "RESHAPER_LATENCY",
    "RESHAPER_TOKENS_SAVED",
    "SNAPSHOT_DURATION",
    "SNAPSHOT_TOTAL",
    "ROLLBACK_TOTAL",
    "ARENA_TEST_DURATION",
    # 装饰器
    "measure_latency",
    "count_requests",
    # 便捷函数
    "record_reshaper_request",
    "record_reshaper_latency",
    "record_tokens_saved",
    "record_snapshot_duration",
    "update_snapshot_total",
    "increment_snapshot_total",
    "decrement_snapshot_total",
    "record_rollback",
    "record_arena_test_duration",
    # 上下文管理器
    "LatencyContext",
    # 类
    "HarnessMetrics",
    # 常量
    "PROMETHEUS_AVAILABLE",
]
