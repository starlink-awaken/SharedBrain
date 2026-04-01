from __future__ import annotations

import json
import logging
import sqlite3
from contextlib import closing
from datetime import datetime
from enum import Enum
from typing import Any

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError:
    try:
        from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
    except ImportError:
        BaseMembrane = object  # type: ignore[misc,assignment]

"""
---
Type: Organ
Status: active
Version: 0.0.0
Owner: '@Sisyphus'
Layer: L3
Summary: Role-based audit logging for the D-Immunity organ.
Tags:
- immunity
Authority: organs/D-Immunity/AGENTS.md
---
"""

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Immunity_Organ ≡ Security_System
# 内涵 ≝ {Scan, Detect, Heal, Protect}
# 外延 ≝ {i | i ∈ D-Immunity ∧ protects(i, System)}
# 功能 ⊢ {ScanThreats, DetectViolations, HealSystem}
# =============================================================================

_log = logging.getLogger(__name__)
logger = logging.getLogger(__name__)

# Configure logging
logger = logging.getLogger(__name__)


class AuditResult(Enum):
    SUCCESS = "success"
    FAILURE = "failure"
    DENIED = "denied"


class RoleAuditLogger(BaseMembrane):
    """
    Logs security and operational events for roles.
    """

    def __init__(self, db_path: str) -> None:
        super().__init__(metadata_path="organs/D-Immunity/organs/role_audit_logger.py")
        self.db_path = db_path
        self._init_db()

    def _init_db(self) -> None:
        """Ensure audit table exists"""
        conn = sqlite3.connect(self.db_path)
        try:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS role_audit_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp REAL NOT NULL,
                    role_id TEXT NOT NULL,
                    action TEXT NOT NULL,
                    resource TEXT NOT NULL,
                    result TEXT NOT NULL,
                    context TEXT,
                    worker_id TEXT
                )
            """
            )
            conn.execute("CREATE INDEX IF NOT EXISTS idx_audit_role ON role_audit_log(role_id)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_audit_time ON role_audit_log(timestamp)")
            conn.commit()
        except sqlite3.Error as e:
            logger.error(f"Failed to init audit db: {e}")
        finally:
            conn.close()

    def log_event(
        self,
        role_id: str,
        action: str,
        resource: str,
        result: AuditResult,
        context: dict[str, Any] = None,
        worker_id: str = None,
    ) -> None:
        """
        Log an event.
        """
        try:
            with closing(sqlite3.connect(self.db_path)) as conn:
                conn.execute(
                    """
                    INSERT INTO role_audit_log (
                        timestamp, role_id, action, resource, result, context, worker_id
                    ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                    (
                        datetime.now().timestamp(),
                        role_id,
                        action,
                        resource,
                        result.value,
                        json.dumps(context or {}),
                        worker_id,
                    ),
                )
                conn.commit()
        except sqlite3.Error as e:
            # Fallback to file log if DB fails
            logger.error(f"Failed to write audit log: {e}")
            logger.info(f"AUDIT FALLBACK: {role_id} {action} {resource} {result} {context}")

    def query_logs(
        self, role_id: str | None = None, limit: int = 100, start_time: float = 0
    ) -> list[dict]:
        """
        Query audit logs.
        """
        query = "SELECT * FROM role_audit_log WHERE timestamp >= ?"
        params = [start_time]

        if role_id:
            query += " AND role_id = ?"
            params.append(role_id)

        query += " ORDER BY timestamp DESC LIMIT ?"
        params.append(limit)

        with closing(sqlite3.connect(self.db_path)) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute(query, params)
            rows = cursor.fetchall()

            return [
                {
                    "id": row["id"],
                    "timestamp": datetime.fromtimestamp(row["timestamp"]).isoformat(),
                    "role_id": row["role_id"],
                    "action": row["action"],
                    "resource": row["resource"],
                    "result": row["result"],
                    "context": json.loads(row["context"]) if row["context"] else {},
                    "worker_id": row["worker_id"],
                }
                for row in rows
            ]
