"""
---
Type: organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: organs/D-Economy/AGENTS.md
Layer: L3
Summary: 'Decentralized reputation tracking for federation nodes.'
---
"""

from __future__ import annotations

import logging
import sqlite3
import time
from typing import Any

try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
except ImportError:
    BaseMembrane = object  # type: ignore[misc,assignment]

_log = logging.getLogger(__name__)

class ReputationLedger(BaseMembrane):
    """
    [RFC-014] 联邦节点声誉账本。
    负责记录和计算每个节点的信用等级。
    """

    def __init__(self, db_path: str = "data/db/core/reputation.db") -> None:
        super().__init__(metadata_path="D-Economy/organs/reputation_ledger.py")
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self._ensure_schema()

    def _ensure_schema(self) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS reputation_nodes (
                    node_id         TEXT PRIMARY KEY,
                    tasks_attempted INTEGER DEFAULT 0,
                    tasks_completed INTEGER DEFAULT 0,
                    total_quality   REAL DEFAULT 0.0,
                    reputation      REAL DEFAULT 0.5,
                    last_updated    REAL NOT NULL
                )
            """)
            conn.commit()

    def report_outcome(self, node_id: str, success: bool, quality: float = 0.5) -> float:
        """记录一次执行结果并更新声誉值。"""
        now = time.time()
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            row = conn.execute("SELECT * FROM reputation_nodes WHERE node_id = ?", (node_id,)).fetchone()
            
            if not row:
                # 新节点初始状态
                attempted = 1
                completed = 1 if success else 0
                quality_sum = quality if success else 0.0
            else:
                attempted = row["tasks_attempted"] + 1
                completed = row["tasks_completed"] + (1 if success else 0)
                quality_sum = row["total_quality"] + (quality if success else 0.0)

            # 计算新声誉: 简单移动平均 (SMA) 思想，可后续引入贝叶斯平滑
            success_rate = completed / attempted
            avg_quality = quality_sum / completed if completed > 0 else 0.5
            
            # Reputation = (Success_Rate * 0.7) + (Avg_Quality * 0.3)
            new_reputation = (success_rate * 0.7) + (avg_quality * 0.3)
            # 限制在 [0.0, 1.0]
            new_reputation = max(0.0, min(1.0, new_reputation))

            conn.execute("""
                INSERT OR REPLACE INTO reputation_nodes 
                (node_id, tasks_attempted, tasks_completed, total_quality, reputation, last_updated)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (node_id, attempted, completed, quality_sum, new_reputation, now))
            conn.commit()
            
            return new_reputation

    def get_reputation(self, node_id: str) -> float:
        """获取特定节点的声誉值。"""
        with sqlite3.connect(self.db_path) as conn:
            row = conn.execute("SELECT reputation FROM reputation_nodes WHERE node_id = ?", (node_id,)).fetchone()
            return row[0] if row else 0.5 # 默认中庸分

    def list_top_nodes(self, limit: int = 10) -> list[dict]:
        """返回声誉最高的 N 个节点。"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute("SELECT * FROM reputation_nodes ORDER BY reputation DESC LIMIT ?", (limit,))
            return [dict(row) for row in cursor.fetchall()]

# 导入 os
import os
