from __future__ import annotations

"""
---
Type: Component
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L3
Summary: 'OrganQuarantine: Registry to block and manage failing system organs.'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Organ Quarantine ≡ Module
# 内涵 ≝ {Organ, Quarantine}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, OrganQuarantine)}
# 功能 ⊢ {Organ_Quarantine, Init_Organ, Validate_Quarantine}
# =============================================================================



import logging
import sqlite3
import time
from typing import Any

from nucleus.Z_Microkernel.facades.path_resolver_facade import get_path_resolver

_log = logging.getLogger(__name__)

class OrganQuarantine:
    """
    [TRK-042] 器官隔离所 (OrganQuarantine)
    负责记录和查询被隔离的器官（故障节点），防止其继续执行任务。
    """

    def __init__(self, db_path: str | None = None) -> None:
        if db_path is None:
            self.db_path = get_path_resolver().resolve_db("immunity", "quarantine.db")
        else:
            self.db_path = db_path
        self._init_db()

    def _get_conn(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._get_conn() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS quarantine_list (
                    organ_id TEXT PRIMARY KEY,
                    reason TEXT,
                    created_at REAL
                )
            """)
            conn.commit()

    def quarantine(self, organ_id: str, reason: str = "System Failure") -> bool:
        """隔离一个器官。"""
        try:
            with self._get_conn() as conn:
                conn.execute(
                    "INSERT OR REPLACE INTO quarantine_list (organ_id, reason, created_at) VALUES (?, ?, ?)",
                    (organ_id, reason, time.time())
                )
                conn.commit()
            _log.warning("☣️ [Quarantine] Organ %s has been QUARANTINED. Reason: %s", organ_id, reason)
            return True
        except sqlite3.Error as e:
            _log.error("❌ [Quarantine] Failed to quarantine organ: %s", e)
            return False

    def is_quarantined(self, organ_id: str) -> bool:
        """检查器官是否在隔离中。"""
        try:
            with self._get_conn() as conn:
                row = conn.execute(
                    "SELECT 1 FROM quarantine_list WHERE organ_id = ?", (organ_id,)
                ).fetchone()
                return row is not None
        except sqlite3.Error:
            return False

    def lift(self, organ_id: str) -> bool:
        """解除隔离。"""
        try:
            with self._get_conn() as conn:
                conn.execute("DELETE FROM quarantine_list WHERE organ_id = ?", (organ_id,))
                conn.commit()
            _log.info("🔓 [Quarantine] Quarantine LIFTED for organ: %s", organ_id)
            return True
        except sqlite3.Error:
            return False

    def get_all(self) -> list[dict[str, Any]]:
        """获取所有隔离清单。"""
        try:
            with self._get_conn() as conn:
                rows = conn.execute("SELECT * FROM quarantine_list").fetchall()
                return [dict(row) for row in rows]
        except sqlite3.Error:
            return []
