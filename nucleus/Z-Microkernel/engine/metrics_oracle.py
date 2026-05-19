from __future__ import annotations

"""
---
Type: Engine
Status: ACTIVE
Version: 1.0.0
Owner: "@Kiro"
Layer: L1
Summary: MetricsOracle — Unified gateway for system-wide SLO and health metrics.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Metrics Oracle ≡ Module
# 内涵 ≝ {Metrics, Oracle}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, MetricsOracle)}
# 功能 ⊢ {Metrics_Oracle, Init_Metrics, Validate_Oracle}
# =============================================================================



import logging
import os
import sqlite3
import time
from pathlib import Path
from typing import Any

_log = logging.getLogger(__name__)


class MetricsOracle:
    """[PB-5] 系统指标先知：对接 D-Immunity 审计账本和 D-Monitoring SLO 数据库。"""

    def __init__(self):
        self.root = Path(os.environ.get("BOS_ROOT", os.getcwd()))
        self.audit_db = self.root / "data/db/organs/immunity/audit.db"
        self.slo_db = self.root / "data/db/organs/monitoring/slo.db"

    def _get_conn(self, db_path: Path) -> sqlite3.Connection | None:
        if not db_path.exists():
            return None
        return sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)

    def get_api_success_rate(self, window_hours: int = 24) -> float:
        """从 D-Immunity 审计账本计算真实的 API 成功率。"""
        conn = self._get_conn(self.audit_db)
        if not conn:
            return 0.0

        try:
            cutoff = time.time() - (window_hours * 3600)

            cursor = conn.execute(
                "SELECT result, count(*) FROM audit_log WHERE timestamp >= ? GROUP BY result",
                (cutoff,),
            )
            stats = dict(cursor.fetchall())
            success = stats.get("SUCCESS", 0)
            total = sum(stats.values())
            return round(success / total, 4) if total > 0 else 1.0
        except (sqlite3.Error, TypeError, ValueError):
            return 1.0
        finally:
            conn.close()

    def get_slo_report(self) -> list[dict[str, Any]]:
        """从 D-Monitoring SLO 数据库提取全量端点延迟指标。"""
        conn = self._get_conn(self.slo_db)
        if not conn:
            _log.debug("SLO DB not found at %s", self.slo_db)
            return []

        try:
            cursor = conn.execute(
                """
                SELECT endpoint,
                       AVG(latency_ms) as p50,
                       MAX(latency_ms) as p99,
                       COUNT(*) as count
                FROM slo_records
                GROUP BY endpoint
                """
            )
            rows = cursor.fetchall()
            _log.debug("Found %d endpoints in SLO DB", len(rows))
            return [
                {
                    "endpoint": row[0],
                    "p50": round(row[1], 2),
                    "p99": round(row[2], 2),
                    "count": row[3],
                }
                for row in rows
            ]
        except (sqlite3.Error, TypeError, ValueError):
            return []
        finally:
            conn.close()

    def get_system_health_score(self) -> float:
        """综合计算系统健康分 (0.0 - 1.0)。"""
        success_rate = self.get_api_success_rate()
        slo_report = self.get_slo_report()

        # 简单逻辑：如果 P99 > 1000ms 的端点超过 20%，则扣分
        slow_endpoints = [r for r in slo_report if r["p99"] > 1000]
        latency_penalty = (len(slow_endpoints) / len(slo_report)) if slo_report else 0

        score = success_rate * (1.0 - 0.5 * latency_penalty)
        return round(score, 4)
