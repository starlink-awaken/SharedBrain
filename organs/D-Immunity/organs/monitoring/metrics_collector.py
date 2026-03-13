from __future__ import annotations

import json
import logging
import sqlite3
import time
from pathlib import Path
from typing import Any

try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):
    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args, **kwargs): pass

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for metrics_collector.py'
Tags:
- auto-metadata
Authority: organs/D-Immunity/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Metrics Collector ≡ Module
# 内涵 ≝ {Metrics, Collector}
# 外延 ≝ {e | e ∈ D-Immunity ∧ implements(e, MetricsCollector)}
# 功能 ⊢ {Metrics_Collector, Init_Metrics, Validate_Collector}
# =============================================================================


"""
指标采集器

负责采集系统级、应用级、业务级指标并存储到时序数据库。
"""

_log = logging.getLogger(__name__)


logger = logging.getLogger(__name__)


class MetricsCollector(BaseMembrane):
    """
    指标采集器

    职责:
    1. 采集系统级指标 (CPU, 内存，磁盘，网络)
    2. 采集应用级指标 (请求延迟，吞吐量，错误率)
    3. 采集业务级指标 (任务完成率，Agent 活跃度，EU 余额)
    4. 存储指标到时序数据库
    """

    def __init__(self, db_path: str | None = None):
        """
        super().__init__()
        初始化指标采集器

        Args:
            db_path: 时序数据库路径，默认使用 traces.db
        """
        if db_path is None:
            db_path = str(Path(__file__).parent.parent / "data" / "traces.db")

        self._db_path = db_path
        # Ensure the data directory exists before opening the database
        db_dir = Path(self._db_path).parent
        db_dir.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _init_db(self) -> None:
        """初始化数据库表"""
        conn = sqlite3.connect(self._db_path)
        cursor = conn.cursor()

        # 创建指标数据表
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp REAL NOT NULL,
                name TEXT NOT NULL,
                type TEXT NOT NULL,
                value REAL NOT NULL,
                labels TEXT,
                created_at REAL DEFAULT (strftime('%s', 'now'))
            )
        """
        )

        # 创建索引
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_metrics_name_ts ON metrics(name, timestamp)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_metrics_timestamp ON metrics(timestamp)")

        conn.commit()
        conn.close()

        logger.info(f"指标数据库已初始化：{self._db_path}")

    def record_metric(
        self,
        name: str,
        value: float,
        metric_type: str = "gauge",
        labels: dict[str, str] | None = None,
    ) -> None:
        """
        记录指标数据

        Args:
            name: 指标名称
            value: 指标值
            metric_type: 指标类型 (counter/gauge/histogram)
            labels: 标签字典
        """
        conn = sqlite3.connect(self._db_path)
        cursor = conn.cursor()

        labels_json = json.dumps(labels) if labels else None

        cursor.execute(
            """
            INSERT INTO metrics (timestamp, name, type, value, labels)
            VALUES (?, ?, ?, ?, ?)
            """,
            (time.time(), name, metric_type, value, labels_json),
        )

        conn.commit()
        conn.close()

        logger.debug(f"记录指标：{name} = {value}")

    def get_metrics(
        self,
        name: str,
        start_time: float | None = None,
        end_time: float | None = None,
        labels: dict[str, str] | None = None,
    ) -> list[dict[str, Any]]:
        """
        查询指标数据

        Args:
            name: 指标名称
            start_time: 开始时间戳
            end_time: 结束时间戳
            labels: 标签过滤

        Returns:
            指标数据列表
        """
        conn = sqlite3.connect(self._db_path)
        cursor = conn.cursor()

        query = "SELECT timestamp, name, value, labels FROM metrics WHERE name = ?"
        params: list[str | float] = [name]

        if start_time:
            query += " AND timestamp >= ?"
            params.append(start_time)

        if end_time:
            query += " AND timestamp <= ?"
            params.append(end_time)

        cursor.execute(query, params)
        rows = cursor.fetchall()

        conn.close()

        return [
            {
                "timestamp": row[0],
                "name": row[1],
                "value": row[2],
                "labels": json.loads(row[3]) if row[3] else {},
            }
            for row in rows
        ]

    def get_latest(self, name: str) -> float | None:
        """
        获取指标最新值

        Args:
            name: 指标名称

        Returns:
            最新指标值或 None
        """
        conn = sqlite3.connect(self._db_path)
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT value FROM metrics
            WHERE name = ?
            ORDER BY timestamp DESC
            LIMIT 1
            """,
            (name,),
        )
        row = cursor.fetchone()

        conn.close()

        return row[0] if row else None

    def get_average(self, name: str, duration_seconds: int = 300) -> float | None:
        """
        获取指标平均值

        Args:
            name: 指标名称
            duration_seconds: 时间窗口 (秒)

        Returns:
            平均指标值或 None
        """
        conn = sqlite3.connect(self._db_path)
        cursor = conn.cursor()

        start_time = time.time() - duration_seconds

        cursor.execute(
            """
            SELECT AVG(value) FROM metrics
            WHERE name = ? AND timestamp >= ?
            """,
            (name, start_time),
        )
        row = cursor.fetchone()

        conn.close()

        return row[0] if row and row[0] else None

    def cleanup_old_data(self, retention_days: int = 7) -> int:
        """
        清理过期数据

        Args:
            retention_days: 保留天数

        Returns:
            删除的数据条数
        """
        conn = sqlite3.connect(self._db_path)
        cursor = conn.cursor()

        cutoff_time = time.time() - (retention_days * 24 * 60 * 60)

        cursor.execute("DELETE FROM metrics WHERE timestamp < ?", (cutoff_time,))
        deleted = cursor.rowcount

        conn.commit()
        conn.close()

        logger.info(f"清理了 {deleted} 条过期指标数据")
        return deleted

    def get_status(self) -> dict[str, Any]:
        """
        获取采集器状态

        Returns:
            状态字典
        """
        conn = sqlite3.connect(self._db_path)
        cursor = conn.cursor()

        # 统计指标数量
        cursor.execute("SELECT COUNT(*) FROM metrics")
        total_count = cursor.fetchone()[0]

        # 统计不同指标类型的数量
        cursor.execute("SELECT name, COUNT(*) as count FROM metrics GROUP BY name")
        metrics_breakdown = {row[0]: row[1] for row in cursor.fetchall()}

        # 获取最新时间戳
        cursor.execute("SELECT MAX(timestamp) FROM metrics")
        latest_timestamp = cursor.fetchone()[0]

        conn.close()

        return {
            "db_path": self._db_path,
            "total_metrics": total_count,
            "metrics_breakdown": metrics_breakdown,
            "latest_timestamp": latest_timestamp,
        }


# 预定义指标常量

# 系统级指标
SYSTEM_CPU_PERCENT = "system.cpu.percent"
SYSTEM_MEMORY_PERCENT = "system.memory.percent"
SYSTEM_DISK_PERCENT = "system.disk.percent"
SYSTEM_DISK_FREE_GB = "system.disk.free_gb"
SYSTEM_NETWORK_RX_BYTES = "system.network.rx_bytes"
SYSTEM_NETWORK_TX_BYTES = "system.network.tx_bytes"

# 应用级指标
APP_REQUEST_LATENCY_MS = "app.request.latency_ms"
APP_REQUEST_THROUGHPUT = "app.request.throughput"
APP_ERROR_RATE = "app.error.rate"
APP_ERROR_COUNT = "app.error.count"
APP_HEALTHCHECK_STATUS = "app.healthcheck.status"
APP_HEALTHCHECK_RESPONSE_MS = "app.healthcheck.response_ms"

# 业务级指标
BIZ_TASK_COMPLETION_RATE = "biz.task.completion_rate"
BIZ_TASK_ACTIVE_COUNT = "biz.task.active_count"
BIZ_TASK_FAILED_COUNT = "biz.task.failed_count"
BIZ_AGENT_ACTIVE_COUNT = "biz.agent.active_count"
BIZ_AGENT_IDLE_COUNT = "biz.agent.idle_count"
BIZ_EU_BALANCE = "biz.eu.balance"
BIZ_EU_CONSUMPTION_RATE = "biz.eu.consumption_rate"
BIZ_COMM_DOMAIN_MESSAGES = "biz.comm.domain_messages"
BIZ_COMM_BUS_LATENCY_MS = "biz.comm.bus_latency_ms"

# 架构级指标
ARCH_COMPLIANCE_VIOLATIONS = "arch.compliance.violations"
ARCH_ADR_COUNT = "arch.adr.count"
ARCH_DEBT_TOTAL = "arch.debt.total"
ARCH_TEST_COVERAGE = "arch.test.coverage"
ARCH_DOC_ALIGNMENT = "arch.doc.alignment"
ARCH_COUPLING_INTER_DOMAIN = "arch.coupling.inter_domain"
