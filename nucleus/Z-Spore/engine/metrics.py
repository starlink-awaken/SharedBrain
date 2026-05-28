"""

---

Type: Infrastructure

Status: ACTIVE

Version: 1.0.0

Owner: '@Sage'

Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md

Layer: L3

---

"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Z_Spore_Component ≡ System_Core
# 内涵 ≝ {Bootstrap, Genesis, DNA_Management}
# 外延 ≝ {c | c ∈ Z-Spore ∧ essential(c, System)}
# 功能 ⊢ {InitializeSystem, ManageDNA, BootstrapArchitecture}
# =============================================================================
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Z_Spore_Component ≡ System_Core
# 内涵 ≝ {Bootstrap, Genesis, DNA_Management}
# 外延 ≝ {c | c ∈ Z-Spore ∧ essential(c, System)}
# 功能 ⊢ {InitializeSystem, ManageDNA, BootstrapArchitecture}
# =============================================================================
# 📊 指标收集系统 (Metrics Collection System)
# 目的: 提供计数器、仪表和直方图等指标类型，用于系统监控和可观测性
import logging
import threading
import time
from dataclasses import dataclass, field
from typing import Any

_log = logging.getLogger(__name__)


@dataclass
class MetricSnapshot:
    """指标快照"""

    name: str
    type: str
    value: float
    labels: dict[str, str] = field(default_factory=dict)
    timestamp: float = field(default_factory=time.time)


class Counter:
    """计数器 - 单调递增的值"""

    def __init__(self, name: str, description: str = "", labels: dict[str, str] = None):
        self.name = name
        self.description = description
        self.labels = labels or {}
        self._value: float = 0
        self._lock = threading.Lock()

    def inc(self, value: float = 1.0) -> None:
        """增加计数"""
        with self._lock:
            self._value += value

    def dec(self, value: float = 1.0) -> None:
        """减少计数"""
        with self._lock:
            self._value -= value

    def get(self) -> float:
        """获取当前值"""
        with self._lock:
            return self._value

    def snapshot(self) -> MetricSnapshot:
        """创建快照"""
        return MetricSnapshot(name=self.name, type="counter", value=self.get(), labels=self.labels)


class Gauge:
    """仪表 - 可以上下波动的值"""

    def __init__(self, name: str, description: str = "", labels: dict[str, str] = None):
        self.name = name
        self.description = description
        self.labels = labels or {}
        self._value: float = 0
        self._lock = threading.Lock()

    def set(self, value: float) -> None:
        """设置值"""
        with self._lock:
            self._value = value

    def inc(self, value: float = 1.0) -> None:
        """增加值"""
        with self._lock:
            self._value += value

    def dec(self, value: float = 1.0) -> None:
        """减少值"""
        with self._lock:
            self._value -= value

    def get(self) -> float:
        """获取当前值"""
        with self._lock:
            return self._value

    def snapshot(self) -> MetricSnapshot:
        """创建快照"""
        return MetricSnapshot(name=self.name, type="gauge", value=self.get(), labels=self.labels)


class Histogram:
    """直方图 - 分布统计"""

    def __init__(
        self,
        name: str,
        description: str = "",
        labels: dict[str, str] = None,
        buckets: list[float] = None,
    ):
        self.name = name
        self.description = description
        self.labels = labels or {}
        self._values: list[float] = []
        self._lock = threading.Lock()

        # 默认桶配置（毫秒）
        self.buckets = buckets or [1, 5, 10, 25, 50, 100, 250, 500, 1000, 2500, 5000, 10000]
        self._bucket_counts: dict[float, int] = dict.fromkeys(self.buckets, 0)
        self._count = 0
        self._sum = 0.0

    def observe(self, value: float) -> None:
        """观察一个值"""
        with self._lock:
            self._values.append(value)
            self._count += 1
            self._sum += value

            # 更新桶计数
            for bucket in self.buckets:
                if value <= bucket:
                    self._bucket_counts[bucket] += 1

    def get_count(self) -> int:
        """获取观察次数"""
        with self._lock:
            return self._count

    def get_sum(self) -> float:
        """获取总和"""
        with self._lock:
            return self._sum

    def get_avg(self) -> float:
        """获取平均值"""
        with self._lock:
            return self._sum / self._count if self._count > 0 else 0

    def get_quantile(self, quantile: float) -> float:
        """获取分位数（0.0-1.0）"""
        with self._lock:
            if not self._values:
                return 0
            sorted_values = sorted(self._values)
            index = int(len(sorted_values) * quantile)
            return sorted_values[min(index, len(sorted_values) - 1)]

    def get_bucket_counts(self) -> dict[float, int]:
        """获取桶计数"""
        with self._lock:
            return self._bucket_counts.copy()

    def snapshot(self) -> MetricSnapshot:
        """创建快照"""
        return MetricSnapshot(
            name=self.name, type="histogram", value=self.get_avg(), labels=self.labels
        )

    def get_stats(self) -> dict[str, Any]:
        """获取完整统计信息"""
        with self._lock:
            if not self._values:
                return {
                    "count": 0,
                    "sum": 0,
                    "avg": 0,
                    "min": 0,
                    "max": 0,
                    "p50": 0,
                    "p90": 0,
                    "p95": 0,
                    "p99": 0,
                    "buckets": self._bucket_counts,
                }

            sorted_values = sorted(self._values)
            return {
                "count": self._count,
                "sum": self._sum,
                "avg": self._sum / self._count,
                "min": sorted_values[0],
                "max": sorted_values[-1],
                "p50": sorted_values[int(len(sorted_values) * 0.5)],
                "p90": sorted_values[int(len(sorted_values) * 0.9)],
                "p95": sorted_values[int(len(sorted_values) * 0.95)],
                "p99": sorted_values[int(len(sorted_values) * 0.99)],
                "buckets": self._bucket_counts,
            }


class MetricsRegistry:
    """指标注册表"""

    def __init__(self):
        self._metrics: dict[str, Any] = {}
        self._lock = threading.Lock()

    def counter(self, name: str, description: str = "", labels: dict[str, str] = None) -> Counter:
        """获取或创建计数器"""
        with self._lock:
            if name not in self._metrics:
                self._metrics[name] = Counter(name, description, labels)
            return self._metrics[name]

    def gauge(self, name: str, description: str = "", labels: dict[str, str] = None) -> Gauge:
        """获取或创建仪表"""
        with self._lock:
            if name not in self._metrics:
                self._metrics[name] = Gauge(name, description, labels)
            return self._metrics[name]

    def histogram(
        self,
        name: str,
        description: str = "",
        labels: dict[str, str] = None,
        buckets: list[float] = None,
    ) -> Histogram:
        """获取或创建直方图"""
        with self._lock:
            if name not in self._metrics:
                self._metrics[name] = Histogram(name, description, labels, buckets)
            return self._metrics[name]

    def get_all(self) -> list[MetricSnapshot]:
        """获取所有指标的快照"""
        with self._lock:
            return [metric.snapshot() for metric in self._metrics.values()]

    def get_by_name(self, name: str) -> Any | None:
        """按名称获取指标"""
        with self._lock:
            return self._metrics.get(name)

    def clear(self) -> None:
        """清除所有指标"""
        with self._lock:
            for metric in self._metrics.values():
                if hasattr(metric, "_values"):
                    with metric._lock:
                        metric._values.clear()
                        metric._count = 0
                        metric._sum = 0.0
                        metric._bucket_counts = dict.fromkeys(metric.buckets, 0)
                elif hasattr(metric, "_value"):
                    with metric._lock:
                        metric._value = 0


# 全局注册表
_global_registry = MetricsRegistry()


def get_registry() -> MetricsRegistry:
    """获取全局指标注册表"""
    return _global_registry


def counter(name: str, description: str = "", labels: dict[str, str] = None) -> Counter:
    """创建计数器的便捷函数"""
    return _global_registry.counter(name, description, labels)


def gauge(name: str, description: str = "", labels: dict[str, str] = None) -> Gauge:
    """创建仪表的便捷函数"""
    return _global_registry.gauge(name, description, labels)


def histogram(
    name: str, description: str = "", labels: dict[str, str] = None, buckets: list[float] = None
) -> Histogram:
    """创建直方图的便捷函数"""
    return _global_registry.histogram(name, description, labels, buckets)


def print_metrics() -> None:
    """打印所有指标"""
    snapshots = _global_registry.get_all()

    _log.info("\n" + "=" * 80)
    _log.info("📊 指标快照")
    _log.info("=" * 80)

    for snapshot in snapshots:
        labels_str = ", ".join([f"{k}={v}" for k, v in snapshot.labels.items()])
        labels_str = f" [{labels_str}]" if labels_str else ""

        _log.info("\n{snapshot.name}{labels_str}")
        _log.info("  类型: {snapshot.type}")
        _log.info("  值: {snapshot.value:.4f}")
        _log.info("  时间戳: {snapshot.timestamp:.3f}")

        # 打印直方图详情
        metric = _global_registry.get_by_name(snapshot.name)
        if isinstance(metric, Histogram):
            metric.get_stats()
            _log.info("  统计:")
            _log.info("    总数: {stats['count']}")
            _log.info("    总和: {stats['sum']:.4f}")
            _log.info("    平均: {stats['avg']:.4f}")
            _log.info("    最小: {stats['min']:.4f}")
            _log.info("    最大: {stats['max']:.4f}")
            _log.info("    P50: {stats['p50']:.4f}")
            _log.info("    P90: {stats['p90']:.4f}")
            _log.info("    P95: {stats['p95']:.4f}")
            _log.info("    P99: {stats['p99']:.4f}")

    _log.info("\n" + "=" * 80 + "\n")


if __name__ == "__main__":
    # 示例：使用指标系统

    # 创建指标
    requests_total = counter("http_requests_total", "Total HTTP requests", {"method": "GET"})
    active_connections = gauge("active_connections", "Active database connections")
    request_duration = histogram("request_duration_ms", "Request duration in milliseconds")

    # 使用指标
    for i in range(100):
        requests_total.inc()
        active_connections.set(5 + i % 10)
        request_duration.observe(10 + i * 5)

    # 打印所有指标
    print_metrics()
