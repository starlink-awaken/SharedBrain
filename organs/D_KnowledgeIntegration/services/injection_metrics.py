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
# Injection Metrics ≡ Module
# 内涵 ≝ {Injection, Metrics}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, InjectionMetrics)}
# 功能 ⊢ {Injection_Metrics, Init_Injection, Validate_Metrics}
# =============================================================================

# ---
# domain: D-KnowledgeIntegration
# layer: service
# status: active
# ---
"""
知识注入指标收集器

追踪知识注入操作的关键指标：
- 注入成功率
- 平均注入耗时
- 缓存命中率
"""


import logging
import time
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from organs.D_Memory.organs.fact_graph import FactGraph

_log = logging.getLogger(__name__)
_MAX_HISTORY_SIZE = 1000


class InjectionMetricsCollector:
    """
    知识注入指标收集器

    追踪HarvestContextInjector的运行指标，提供实时统计和历史记录。
    """

    def __init__(self, factgraph: FactGraph | None = None) -> None:
        """
        初始化指标收集器

        Args:
            factgraph: FactGraph实例，用于获取缓存统计
        """
        self._factgraph = factgraph
        self._stats: dict[str, int | float] = {
            "total_injections": 0,
            "successful_injections": 0,
            "failed_injections": 0,
            "total_injection_time_ms": 0.0,
            "cache_hits": 0,
            "cache_misses": 0,
        }
        self._injection_history: list[dict[str, Any]] = []

    def record_injection(
        self,
        success: bool,
        duration_ms: float,
        cache_hit: bool = False,
        error_message: str | None = None,
    ) -> None:
        """
        记录一次注入操作

        Args:
            success: 注入是否成功
            duration_ms: 操作耗时(毫秒)
            cache_hit: 是否命中缓存
            error_message: 失败时的错误信息
        """
        self._stats["total_injections"] += 1

        if success:
            self._stats["successful_injections"] += 1
            self._stats["total_injection_time_ms"] += duration_ms
        else:
            self._stats["failed_injections"] += 1

        if cache_hit:
            self._stats["cache_hits"] += 1
        else:
            self._stats["cache_misses"] += 1

        # 记录历史（限制大小避免内存溢出）
        record = {
            "timestamp": time.time(),
            "success": success,
            "duration_ms": duration_ms,
            "cache_hit": cache_hit,
            "error": error_message or "",
        }
        self._injection_history.append(record)
        if len(self._injection_history) > _MAX_HISTORY_SIZE:
            self._injection_history.pop(0)

        _log.debug(
            "Injection recorded: success=%s, duration=%.1fms, cache_hit=%s",
            success,
            duration_ms,
            cache_hit,
        )

    def record_failure(self, error_message: str, duration_ms: float = 0.0) -> None:
        """
        记录一次失败的注入操作

        Args:
            error_message: 错误信息
            duration_ms: 失败前的耗时
        """
        self.record_injection(success=False, duration_ms=duration_ms, error_message=error_message)

    def get_metrics(self) -> dict[str, Any]:
        """
        获取当前指标

        Returns:
            包含所有指标的字典
        """
        successful = int(self._stats["successful_injections"])
        total = int(self._stats["total_injections"])

        avg_time = 0.0
        if successful > 0:
            avg_time = float(self._stats["total_injection_time_ms"]) / successful

        cache_hits = int(self._stats["cache_hits"])
        cache_misses = int(self._stats["cache_misses"])
        cache_total = cache_hits + cache_misses
        cache_hit_rate = 0.0
        if cache_total > 0:
            cache_hit_rate = float(cache_hits) / cache_total

        success_rate = 0.0
        if total > 0:
            success_rate = float(successful) / total

        # 从FactGraph获取额外缓存统计（如果可用）
        fg_cache_stats: dict[str, Any] = {}
        if self._factgraph is not None:
            try:
                cache_stats_result = self._factgraph.get_cache_stats()
                if isinstance(cache_stats_result, dict):
                    fg_cache_stats = cache_stats_result
            except (AttributeError, OSError, RuntimeError):
                fg_cache_stats = {}

        return {
            "total_injections": total,
            "successful_injections": successful,
            "failed_injections": int(self._stats["failed_injections"]),
            "avg_injection_time_ms": round(avg_time, 2),
            "cache_hit_rate": round(cache_hit_rate, 4),
            "success_rate": round(success_rate, 4),
            "factgraph_cache_stats": fg_cache_stats,
        }

    def get_history(self, limit: int = 100) -> list[dict[str, Any]]:
        """
        获取注入历史记录

        Args:
            limit: 返回记录的最大数量

        Returns:
            历史记录列表
        """
        return self._injection_history[-limit:]

    def reset_metrics(self) -> None:
        """重置所有计数器"""
        self._stats = {
            "total_injections": 0,
            "successful_injections": 0,
            "failed_injections": 0,
            "total_injection_time_ms": 0.0,
            "cache_hits": 0,
            "cache_misses": 0,
        }
        self._injection_history = []
        _log.info("Injection metrics reset")

    def get_summary(self) -> str:
        """
        获取指标摘要字符串

        Returns:
            格式化的摘要信息
        """
        metrics = self.get_metrics()
        return (
            f"Injections: {metrics['total_injections']} "
            f"(success: {metrics['successful_injections']}, "
            f"failed: {metrics['failed_injections']}) | "
            f"Avg time: {metrics['avg_injection_time_ms']:.1f}ms | "
            f"Cache hit rate: {metrics['cache_hit_rate']:.1%}"
        )


# 全局单例
_injection_metrics_collector: InjectionMetricsCollector | None = None


def get_injection_metrics_collector(
    factgraph: FactGraph | None = None,
) -> InjectionMetricsCollector:
    """
    获取注入指标收集器单例

    Args:
        factgraph: FactGraph实例

    Returns:
        InjectionMetricsCollector实例
    """
    global _injection_metrics_collector
    if _injection_metrics_collector is None:
        _injection_metrics_collector = InjectionMetricsCollector(factgraph)
    return _injection_metrics_collector


def reset_injection_metrics_collector() -> None:
    """重置全局指标收集器"""
    global _injection_metrics_collector
    _injection_metrics_collector = None
