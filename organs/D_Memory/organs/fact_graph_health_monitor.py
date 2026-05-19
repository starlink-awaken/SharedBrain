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
# Fact Graph Health Monitor ≡ Monitor
# 内涵 ≝ {Fact, Graph, Health, Monitor}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, FactGraphHealthMonitor)}
# 功能 ⊢ {Fact_Graph, Graph_Health, Health_Init}
# =============================================================================

# ---
# domain: D-Memory
# layer: organ
# status: active
# ---
"""
FactGraph健康度监控

定期检查FactGraph的健康状态，包括：
- 数据库连接状态
- 三元组总数
- 查询延迟
- 写入延迟
"""


import logging
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from organs.D_Memory.organs.fact_graph import FactGraph

from organs.D_Memory.organs.storage_dal import (
    SQLiteError,
    SQLiteOperationalError,
    SQLiteRelationalProvider,
)

_log = logging.getLogger(__name__)


class FactGraphHealthMonitor:
    """
    FactGraph健康监控器

    执行健康检查并返回状态报告。
    """

    def __init__(self, factgraph: FactGraph | None = None) -> None:
        """
        初始化健康监控器

        Args:
            factgraph: FactGraph实例，如果为None则尝试创建
        """
        self._factgraph = factgraph
        self._last_check: dict[str, Any] | None = None
        self._last_check_time: float | None = None

    def check_health(self, force_refresh: bool = False) -> dict[str, Any]:
        """
        执行健康检查

        Args:
            force_refresh: 强制重新检查，不使用缓存结果

        Returns:
            健康状态字典
        """
        # 缓存5分钟
        if (
            not force_refresh
            and self._last_check is not None
            and self._last_check_time is not None
            and (time.time() - self._last_check_time) < 300
        ):
            return self._last_check

        health_status: dict[str, Any] = {
            "is_healthy": False,
            "timestamp": datetime.now(UTC).isoformat(),
            "total_triples": 0,
            "query_latency_ms": 0.0,
            "write_latency_ms": 0.0,
            "db_path": "",
            "db_size_bytes": 0,
            "cache_stats": {},
            "error": None,
        }

        try:
            # 获取FactGraph实例
            fg = self._factgraph
            if fg is None:
                try:
                    from organs.D_Memory.organs.fact_graph import FactGraph as FG

                    fg = FG()
                except (ImportError, OSError, RuntimeError) as exc:
                    health_status["error"] = f"Failed to create FactGraph: {exc}"
                    return health_status

            self._factgraph = fg
            health_status["db_path"] = str(fg.db_path)

            # 检查数据库文件
            db_path = Path(fg.db_path)
            if db_path.exists():
                health_status["db_size_bytes"] = db_path.stat().st_size
            else:
                health_status["error"] = f"Database file not found: {fg.db_path}"
                return health_status

            # 测量查询延迟
            t0 = time.monotonic()
            try:
                results = fg.query()
                query_time = (time.monotonic() - t0) * 1000
                health_status["query_latency_ms"] = round(query_time, 2)
            except (SQLiteOperationalError, SQLiteError) as exc:
                health_status["error"] = f"Query failed: {exc}"
                return health_status

            # 统计三元组数量
            if results:
                health_status["total_triples"] = len(results)
            else:
                # 如果query()返回空，尝试直接SQL统计
                try:
                    provider = SQLiteRelationalProvider(str(fg.db_path))
                    provider.connect()
                    try:
                        row = provider.fetch_one("SELECT COUNT(*) AS count FROM fact_triples")
                    finally:
                        provider.disconnect()
                    health_status["total_triples"] = int(row["count"]) if row else 0
                except (OSError, SQLiteOperationalError, SQLiteError, AttributeError) as exc:
                    health_status["error"] = f"Count query failed: {exc}"
                    return health_status

            # 测量写入延迟（使用内存数据库隔离，不污染真实存储）
            t0 = time.monotonic()
            try:
                # 使用内存数据库测试写入性能，避免污染真实数据
                in_memory_provider = SQLiteRelationalProvider(":memory:")
                in_memory_provider.connect()
                try:
                    in_memory_provider.execute(
                        "CREATE TABLE IF NOT EXISTS fact_triples "
                        "(id INTEGER PRIMARY KEY, sub TEXT, pred TEXT, obj TEXT)"
                    )
                    in_memory_provider.execute(
                        "INSERT INTO fact_triples (sub, pred, obj) VALUES (?, ?, ?)",
                        ("__health_check__", "test", str(time.time())),
                    )
                finally:
                    in_memory_provider.disconnect()
                write_time = (time.monotonic() - t0) * 1000
                health_status["write_latency_ms"] = round(write_time, 2)
            except (SQLiteOperationalError, SQLiteError, OSError) as exc:
                health_status["error"] = f"Write test failed: {exc}"
                return health_status

            # 获取缓存统计
            try:
                cache_stats_result = fg.get_cache_stats()
                if isinstance(cache_stats_result, dict):
                    health_status["cache_stats"] = cache_stats_result
                else:
                    health_status["cache_stats"] = {}
            except (AttributeError, OSError):
                # get_cache_stats可能不存在
                health_status["cache_stats"] = {}

            # 判断健康状态
            health_status["is_healthy"] = (
                health_status["total_triples"] >= 0
                and health_status["query_latency_ms"] < 5000  # 查询延迟小于5秒
                and health_status["write_latency_ms"] < 1000  # 写入延迟小于1秒
                and health_status["error"] is None
            )

        except (
            AttributeError,
            OSError,
            RuntimeError,
            SQLiteOperationalError,
            SQLiteError,
            TypeError,
            ValueError,
        ) as exc:
            health_status["error"] = f"Health check exception: {exc}"
            _log.error(f"Health check failed: {exc}", exc_info=True)

        # 缓存结果
        self._last_check = health_status
        self._last_check_time = time.time()

        return health_status

    def get_health_summary(self) -> str:
        """
        获取健康状态摘要

        Returns:
            格式化的摘要信息
        """
        health = self.check_health()
        status_icon = "✓" if health["is_healthy"] else "✗"
        error_msg = f" - {health['error']}" if health.get("error") else ""

        return (
            f"{status_icon} FactGraph: {health['total_triples']} triples | "
            f"Query: {health['query_latency_ms']:.1f}ms | "
            f"Write: {health['write_latency_ms']:.1f}ms"
            f"{error_msg}"
        )

    def get_prometheus_metrics(self) -> str:
        """
        生成Prometheus格式的指标

        Returns:
            Prometheus文本格式指标
        """
        health = self.check_health()
        lines = [
            "# HELP factgraph_healthy FactGraph health status (1=healthy, 0=unhealthy)",
            "# TYPE factgraph_healthy gauge",
            f"factgraph_healthy {1 if health['is_healthy'] else 0}",
            "",
            "# HELP factgraph_triples_total Total number of triples in FactGraph",
            "# TYPE factgraph_triples_total gauge",
            f"factgraph_triples_total {health['total_triples']}",
            "",
            "# HELP factgraph_query_latency_seconds FactGraph query latency in seconds",
            "# TYPE factgraph_query_latency_seconds gauge",
            f"factgraph_query_latency_seconds {health['query_latency_ms'] / 1000:.4f}",
            "",
            "# HELP factgraph_write_latency_seconds FactGraph write latency in seconds",
            "# TYPE factgraph_write_latency_seconds gauge",
            f"factgraph_write_latency_seconds {health['write_latency_ms'] / 1000:.4f}",
        ]
        return "\n".join(lines)


# 全局单例
_health_monitor: FactGraphHealthMonitor | None = None


def get_health_monitor(
    factgraph: FactGraph | None = None,
) -> FactGraphHealthMonitor:
    """
    获取健康监控器单例

    Args:
        factgraph: FactGraph实例

    Returns:
        FactGraphHealthMonitor实例
    """
    global _health_monitor
    if _health_monitor is None:
        _health_monitor = FactGraphHealthMonitor(factgraph)
    return _health_monitor
