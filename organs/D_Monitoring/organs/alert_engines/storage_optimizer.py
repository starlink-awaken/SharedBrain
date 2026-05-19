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
# Storage Optimizer ≡ Module
# 内涵 ≝ {Storage, Optimizer}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, StorageOptimizer)}
# 功能 ⊢ {Storage_Optimizer, Init_Storage, Validate_Optimizer}
# =============================================================================

"""
---
Type: Organ
Layer: L4
Domain: D-Monitoring
Status: ACTIVE
Updated: "2026-04-02"
Summary: Storage optimizer with downsampling for time-series data
---

Storage Optimizer - 存储优化器

实现数据降采样策略，减少长期存储空间占用，同时保留关键信息。
"""


import logging
import sqlite3
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
from nucleus.Z_Microkernel.utilities.sqlite_utils import managed_connection

logger = logging.getLogger(__name__)


@dataclass
class DownsamplingRule:
    """降采样规则"""
    retention_days: int
    interval_minutes: int
    aggregation: str  # 'avg', 'min', 'max', 'p95', 'p99'


class StorageOptimizer(BaseMembrane):
    """存储优化器

    实现多级降采样策略：
    - 0-7天: 原始数据 (1分钟粒度)
    - 7-30天: 5分钟聚合
    - 30-365天: 1小时聚合
    - >365天: 1天聚合

    Example:
        >>> optimizer = StorageOptimizer(db_path="data/monitoring/metrics.db")
        >>> await optimizer.run_optimization()
    """

    # 默认降采样规则
    DEFAULT_RULES = [
        DownsamplingRule(7, 1, "avg"),      # 7天内: 1分钟
        DownsamplingRule(30, 5, "avg"),     # 7-30天: 5分钟
        DownsamplingRule(365, 60, "avg"),   # 30天-1年: 1小时
        DownsamplingRule(365*10, 1440, "avg"),  # >1年: 1天
    ]

    # 异常事件保留表
    ANOMALY_TABLES = ["anomaly_history", "alert_history"]

    def __init__(
        self,
        db_path: str = "data/db/organs/monitoring/metrics.db",
        rules: list[DownsamplingRule] | None = None
    ) -> None:
        super().__init__(metadata_path="organs/D-Monitoring/organs/alert_engines/storage_optimizer.py")
        self.db_path = Path(db_path)
        self.rules = rules or self.DEFAULT_RULES
        self._stats: dict[str, Any] = {}

    async def run_optimization(self) -> dict[str, Any]:
        """运行存储优化

        Returns:
            优化统计信息
        """
        self._stats = {
            "start_time": datetime.now(UTC).isoformat(),
            "tables_processed": [],
            "rows_deleted": 0,
            "rows_aggregated": 0,
            "space_saved_mb": 0
        }

        try:
            # 获取优化前的空间使用
            space_before = self._get_db_size()

            # 处理趋势数据表
            await self._downsample_trend_data()

            # 清理过期数据
            await self._cleanup_expired_data()

            # 执行VACUUM (SQLite)
            await self._vacuum_database()

            # 计算节省的空间
            space_after = self._get_db_size()
            self._stats["space_saved_mb"] = max(0, space_before - space_after)

            self._stats["end_time"] = datetime.now(UTC).isoformat()
            self._stats["success"] = True

            logger.info(f"[StorageOptimizer] Saved {self._stats['space_saved_mb']:.2f} MB, "
                       f"deleted {self._stats['rows_deleted']} rows")

        except (sqlite3.Error, OSError) as e:
            logger.exception("Storage optimization failed")
            self._stats["success"] = False
            self._stats["error"] = str(e)

        return self._stats

    async def _downsample_trend_data(self) -> None:
        """降采样趋势数据"""
        # 检查表是否存在
        if not self._table_exists("trend_data"):
            return

        now = datetime.now(UTC)

        for i, rule in enumerate(self.rules):
            # 计算时间范围
            end_date = now - timedelta(days=sum(r.retention_days for r in self.rules[:i]))
            start_date = end_date - timedelta(days=rule.retention_minutes)

            if start_date < now - timedelta(days=365*2):  # 最多处理2年
                break

            # 降采样这个时间范围的数据
            await self._downsample_range(
                "trend_data",
                start_date,
                end_date,
                rule.interval_minutes,
                rule.aggregation
            )

    async def _downsample_range(
        self,
        table: str,
        start_date: datetime,
        end_date: datetime,
        interval_minutes: int,
        aggregation: str
    ) -> None:
        """降采样指定时间范围"""
        try:
            with managed_connection(sqlite3.connect(self.db_path)) as conn:
                # 计算时间窗口
                cursor = conn.cursor()

                # 获取这个时间窗口内的所有端点和指标
                cursor.execute(f"""
                    SELECT DISTINCT endpoint, metric_name
                    FROM {table}
                    WHERE timestamp >= ? AND timestamp < ?
                """, (start_date.timestamp(), end_date.timestamp()))

                distinct_metrics = cursor.fetchall()

                for endpoint, metric_name in distinct_metrics:
                    # 按时间窗口聚合
                    await self._aggregate_metric_window(
                        conn, table, endpoint, metric_name,
                        start_date, end_date, interval_minutes, aggregation
                    )

                self._stats["tables_processed"].append(table)

        except (sqlite3.Error, OSError) as e:
            logger.error(f"Failed to downsample range {start_date} to {end_date}: {e}")

    async def _aggregate_metric_window(
        self,
        conn: sqlite3.Connection,
        table: str,
        endpoint: str,
        metric_name: str,
        start_date: datetime,
        end_date: datetime,
        interval_minutes: int,
        aggregation: str
    ) -> None:
        """聚合单个指标的窗口数据"""
        cursor = conn.cursor()

        # 计算聚合
        cursor.execute(f"""
            SELECT
                strftime('%Y-%m-%d %H:%M', datetime(timestamp, 'unixepoch'),
                         '-{interval_minutes} minutes') as window,
                {self._get_aggregation_sql(aggregation)}(value) as agg_value,
                MIN(value) as min_value,
                MAX(value) as max_value,
                COUNT(*) as count,
                AVG(value) as avg_value
            FROM {table}
            WHERE endpoint = ? AND metric_name = ?
              AND timestamp >= ? AND timestamp < ?
            GROUP BY window
        """, (endpoint, metric_name, start_date.timestamp(), end_date.timestamp()))

        aggregated = cursor.fetchall()

        if not aggregated:
            return

        # 删除原始数据
        cursor.execute(f"""
            DELETE FROM {table}
            WHERE endpoint = ? AND metric_name = ?
              AND timestamp >= ? AND timestamp < ?
        """, (endpoint, metric_name, start_date.timestamp(), end_date.timestamp()))

        deleted = cursor.rowcount
        self._stats["rows_deleted"] += deleted

        # 插入聚合数据 (到新表或标记为聚合)
        for row in aggregated:
            window, agg_value, min_val, max_val, count, avg_val = row

            # 解析窗口时间
            window_time = datetime.strptime(window + ":00", "%Y-%m-%d %H:%M:%S")

            cursor.execute(f"""
                INSERT INTO {table} (
                    endpoint, metric_name, timestamp, value,
                    is_aggregated, sample_count, min_value, max_value
                ) VALUES (?, ?, ?, ?, 1, ?, ?, ?)
            """, (
                endpoint, metric_name, window_time.timestamp(), agg_value,
                count, min_val, max_val
            ))

        self._stats["rows_aggregated"] += len(aggregated)

    def _get_aggregation_sql(self, aggregation: str) -> str:
        """获取聚合函数的SQL"""
        aggregations = {
            "avg": "AVG",
            "min": "MIN",
            "max": "MAX",
            "p95": "MAX",  # SQLite没有内置percentile
            "p99": "MAX",
        }
        return aggregations.get(aggregation, "AVG")

    async def _cleanup_expired_data(self) -> None:
        """清理过期数据（保留异常事件）"""
        max_retention_days = sum(r.retention_days for r in self.rules)
        cutoff_date = datetime.now(UTC) - timedelta(days=max_retention_days)

        with managed_connection(sqlite3.connect(self.db_path)) as conn:
            cursor = conn.cursor()

            # 获取所有表
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = cursor.fetchall()

            for (table_name,) in tables:
                # 跳过异常事件表
                if table_name in self.ANOMALY_TABLES:
                    continue

                # 检查是否有timestamp列
                try:
                    cursor.execute(f"PRAGMA table_info({table_name})")
                    columns = cursor.fetchall()
                    has_timestamp = any(col[1] == 'timestamp' for col in columns)

                    if has_timestamp:
                        cursor.execute(f"""
                            DELETE FROM {table_name}
                            WHERE timestamp < ?
                        """, (cutoff_date.timestamp(),))

                        self._stats["rows_deleted"] += cursor.rowcount

                except (sqlite3.Error, OSError) as e:
                    logger.debug(f"Skipping table {table_name}: {e}")

    async def _vacuum_database(self) -> None:
        """执行数据库VACUUM"""
        try:
            with managed_connection(sqlite3.connect(self.db_path)) as conn:
                conn.execute("VACUUM")
        except (sqlite3.Error, OSError) as e:
            logger.error(f"VACUUM failed: {e}")

    def _table_exists(self, table_name: str) -> bool:
        """检查表是否存在"""
        try:
            with managed_connection(sqlite3.connect(self.db_path)) as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",
                    (table_name,)
                )
                return cursor.fetchone() is not None
        except (sqlite3.Error, OSError):
            return False

    def _get_db_size(self) -> float:
        """获取数据库大小 (MB)"""
        try:
            return self.db_path.stat().st_size / (1024 * 1024)
        except OSError:
            return 0.0

    def get_stats(self) -> dict[str, Any]:
        """获取优化统计"""
        return self._stats.copy()
