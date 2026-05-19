from __future__ import annotations

"""
---
Type: Engine Component
Status: ACTIVE
Version: 1.0.0
Owner: '@Architect'
Layer: Z-Microkernel
Summary: "SessionManager handles role possession and context persistence"
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Session Manager ≡ Manager
# 内涵 ≝ {Session, Manager}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, SessionManager)}
# 功能 ⊢ {Session_Manager, Init_Session, Validate_Manager}
# =============================================================================
import json
import logging
import os
import sqlite3
import uuid
from typing import Any

from nucleus.Z_Microkernel.organs.paths import ProjectPaths
from nucleus.Z_Microkernel.utilities.sqlite_utils import managed_connection
from nucleus.Z_Spore.interfaces.role import Role

_log = logging.getLogger(__name__)


class SessionManager:
    """
    SessionManager handles the lifecycle of Agent sessions,
    including role possession and persistent state across restarts.
    """

    def __init__(self, storage_path: str | None = None):
        if storage_path is None:
            # Default to a shared location in the workspace
            root = os.environ.get("BOS_ROOT", ".")
            storage_path = os.path.join(root, str(ProjectPaths.get_core_db_path("sessions.db")))

        self.storage_path = storage_path
        self._init_db()

    def _init_db(self):
        os.makedirs(os.path.dirname(self.storage_path), exist_ok=True)
        with managed_connection(sqlite3.connect(self.storage_path)) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS sessions (
                    session_id TEXT PRIMARY KEY,
                    soul_data TEXT,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """
            )

    def create_session(self, soul_data: dict[str, Any]) -> str:
        session_id = str(uuid.uuid4())
        with managed_connection(sqlite3.connect(self.storage_path)) as conn:
            conn.execute(
                "INSERT INTO sessions (session_id, soul_data) VALUES (?, ?)",
                (session_id, json.dumps(soul_data)),
            )
        return session_id

    def get_current_role(self, session_id: str) -> Role | None:
        with managed_connection(sqlite3.connect(self.storage_path)) as conn:
            cursor = conn.execute(
                "SELECT soul_data FROM sessions WHERE session_id = ?", (session_id,)
            )
            row = cursor.fetchone()
            if row:
                return Role(json.loads(row[0]))
        return None

    def update_session_trait(self, session_id: str, trait_key: str, value: Any):
        role = self.get_current_role(session_id)
        if role:
            role.update_trait(trait_key, value)
            with managed_connection(sqlite3.connect(self.storage_path)) as conn:
                conn.execute(
                    "UPDATE sessions SET soul_data = ?, updated_at = CURRENT_TIMESTAMP WHERE session_id = ?",
                    (json.dumps(role.soul.__dict__), session_id),
                )
