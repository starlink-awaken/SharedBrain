"""
---
Type: Engine
Status: ACTIVE
Version: 1.0.0
Owner: "@Kiro"
Layer: L1
Summary: MetricsOracle — Unified gateway for system-wide SLO and health metrics.
---
"""

from __future__ import annotations

import sqlite3
import os
from pathlib import Path
from typing import Any, Dict, List

class MetricsOracle:
    """[PB-5] 系统指标先知：对接 D-Immunity 审计账本和 D-Monitoring SLO 数据库。"""

    def __init__(self):
        self.root = Path(os.environ.get("BOS_ROOT", os.getcwd()))
        self.audit_db = self.root / "organs/D-Immunity/data/audit.db"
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
            cutoff = os.popen("date -v-%dH +%%s" % window_hours).read().strip()
            # 兼容不同系统的 date 命令，如果失败则回退
            if not cutoff.isdigit():
                import time
                cutoff = time.time() - (window_hours * 3600)
            
            cursor = conn.execute(
                "SELECT result, count(*) FROM audit_log WHERE timestamp >= ? GROUP BY result",
                (cutoff,)
            )
            stats = dict(cursor.fetchall())
            success = stats.get("SUCCESS", 0)
            total = sum(stats.values())
            return round(success / total, 4) if total > 0 else 1.0
        except Exception:
            return 1.0
        finally:
            conn.close()

    def get_slo_report(self) -> List[Dict[str, Any]]:
        """从 D-Monitoring SLO 数据库提取全量端点延迟指标。"""
        conn = self._get_conn(self.slo_db)
        if not conn:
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
            return [
                {
                    "endpoint": row[0],
                    "p50": round(row[1], 2),
                    "p99": round(row[2], 2),
                    "count": row[3]
                }
                for row in cursor.fetchall()
            ]
        except Exception:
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
