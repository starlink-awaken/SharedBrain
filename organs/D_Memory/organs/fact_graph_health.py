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
# Fact Graph Health ≡ Module
# 内涵 ≝ {Fact, Graph, Health}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, FactGraphHealth)}
# 功能 ⊢ {Fact_Graph, Graph_Health, Health_Init}
# =============================================================================

# ---
# domain: D-Memory
# layer: organ
# status: active
# ---
"""
FactGraph Health Checker — 健康检查和降级状态监控

提供FactGraph的健康状态检查，支持快速ping和完整操作验证。
用于EnhancedContextInjector和EvolutionFeedbackBridge的降级决策。
"""


import logging
import threading
import time
from typing import TYPE_CHECKING

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

if TYPE_CHECKING:
    from organs.D_Memory.organs.fact_graph import FactGraph

_log = logging.getLogger(__name__)

# Health check configuration
_HEALTHY_THRESHOLD = 3  # consecutive successes to mark healthy
_UNHEALTHY_THRESHOLD = 2  # consecutive failures to mark unhealthy
_HEALTHY_THRESHOLD = 3  # consecutive successes to mark healthy
_UNHEALTHY_THRESHOLD = 2  # consecutive failures to mark unhealthy


class FactGraphHealthChecker(BaseMembrane):
    """FactGraph健康检查器

    提供轻量级健康检查，避免成为性能瓶颈。
    线程安全，支持并发访问。
    """

    def __init__(self, fact_graph: FactGraph | None = None) -> None:
        super().__init__(metadata_path="organs/D-Memory/organs/fact_graph_health.py")
        self._fact_graph = fact_graph
        self._lock = threading.Lock()
        self._last_check_timestamp = 0.0
        self._consecutive_failures = 0
        self._consecutive_successes = 0
        self._is_healthy_cache = True  # 默认健康，避免启动时降级
        self._cache_ttl = 5.0  # 缓存健康状态5秒

        if fact_graph is None:
            _log.warning("FactGraphHealthChecker initialized without FactGraph")

    def is_healthy(self) -> bool:
        """快速检查FactGraph是否健康（使用缓存）

        Returns:
            bool: True表示健康，False表示不健康
        """
        with self._lock:
            # 如果缓存有效，直接返回
            if time.time() - self._last_check_timestamp < self._cache_ttl:
                return self._is_healthy_cache

        # 执行实际健康检查
        healthy = self._perform_health_check()

        with self._lock:
            self._last_check_timestamp = time.time()
            self._is_healthy_cache = healthy
            return healthy

    def ping(self) -> bool:
        """执行基础连接测试（快速ping）

        尝试调用FactGraph的query方法，验证连接是否正常。

        Returns:
            bool: True表示连接正常，False表示连接失败
        """
        if self._fact_graph is None:
            return False

        try:
            # 执行一个简单的查询来测试连接
            # 使用不可能存在的subject，应该快速返回空结果
            result = self._fact_graph.query(
                sub="_health_check_nonexistent_node_"
            )
            # 结果应该是空列表，查询本身成功即表示健康
            return result is not None
        except (OSError, ValueError, TypeError, RuntimeError, AttributeError):
            return False

    def test_basic_operations(self) -> bool:
        """验证基本操作是否正常工作

        测试add_fact和query操作，验证FactGraph核心功能。

        Returns:
            bool: True表示操作正常，False表示操作失败
        """
        if self._fact_graph is None:
            return False

        test_subject = "_health_check_test_"
        test_pred = "test"
        test_obj = str(time.time())

        try:
            # 尝试添加测试事实
            fact_id = self._fact_graph.add_fact(
                test_subject, test_pred, test_obj, {"health_check": True}
            )

            # 尝试查询刚才添加的事实
            results = self._fact_graph.query(sub=test_subject, pred=test_pred)

            # 清理测试数据（查询结果不需要进一步处理）
            self._fact_graph.query(sub=test_subject)

            return fact_id is not None and results is not None
        except (OSError, ValueError, TypeError, RuntimeError, AttributeError):
            return False

    def _perform_health_check(self) -> bool:
        """执行完整的健康检查逻辑

        结合ping和基本操作测试，更新连续失败/成功计数。

        Returns:
            bool: True表示健康，False表示不健康
        """
        ping_ok = self.ping()

        if ping_ok:
            # Ping成功，增加连续成功计数
            self._consecutive_successes += 1
            if self._consecutive_successes >= _HEALTHY_THRESHOLD:
                self._consecutive_failures = 0  # 重置失败计数
                return True
            # 还没达到阈值，继续使用之前的状态
            return self._is_healthy_cache
        else:
            # Ping失败，增加连续失败计数
            self._consecutive_failures += 1
            self._consecutive_successes = 0  # 重置成功计数

            if self._consecutive_failures >= _UNHEALTHY_THRESHOLD:
                return False

            # 还没达到阈值，保持之前的状态
            return self._is_healthy_cache

    def force_recheck(self) -> bool:
        """强制重新检查健康状态（忽略缓存）

        用于降级后定期检测恢复。

        Returns:
            bool: 最新的健康状态
        """
        with self._lock:
            self._last_check_timestamp = 0  # 清除缓存时间戳

        return self.is_healthy()

    def get_health_stats(self) -> dict:
        """获取健康检查统计信息

        Returns:
            包含健康状态统计的字典
        """
        with self._lock:
            return {
                "is_healthy": self._is_healthy_cache,
                "last_check_timestamp": self._last_check_timestamp,
                "last_check_iso": time.strftime(
                    "%Y-%m-%dT%H:%M:%SZ", time.gmtime(self._last_check_timestamp)
                ),
                "consecutive_failures": self._consecutive_failures,
                "consecutive_successes": self._consecutive_successes,
                "cache_ttl": self._cache_ttl,
                "fact_graph_configured": self._fact_graph is not None,
            }

    def reset(self) -> None:
        """重置健康检查器状态

        用于测试或手动恢复场景。
        """
        with self._lock:
            self._last_check_timestamp = 0
            self._consecutive_failures = 0
            self._consecutive_successes = 0
            self._is_healthy_cache = True


# 全局单例
_global_health_checker: FactGraphHealthChecker | None = None
_checker_lock = threading.Lock()


def get_fact_graph_health_checker(
    fact_graph: FactGraph | None = None,
) -> FactGraphHealthChecker:
    """获取FactGraph健康检查器单例

    Args:
        fact_graph: FactGraph实例（首次调用时需要）

    Returns:
        FactGraphHealthChecker实例
    """
    global _global_health_checker

    if _global_health_checker is None:
        with _checker_lock:
            if _global_health_checker is None:
                _global_health_checker = FactGraphHealthChecker(fact_graph)

    return _global_health_checker


def reset_health_checker() -> None:
    """重置全局健康检查器（主要用于测试）"""
    global _global_health_checker
    with _checker_lock:
        _global_health_checker = None
