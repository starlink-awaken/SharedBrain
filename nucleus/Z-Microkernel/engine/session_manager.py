"""
---
Type: Engine
Status: Active
Layer: L2
Summary: Session manager tracking soul sessions with in-memory and SQLite-backed persistence
Owner: bos-core
Version: 1.0.0
module: session_manager
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""

from __future__ import annotations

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
import sqlite3
import uuid
from typing import Any

_log = logging.getLogger(__name__)


class RoleSnapshot:
    """Lightweight snapshot of a session's current role/soul state."""

    def __init__(self, role_id: str, soul: _SoulData) -> None:
        self.role_id = role_id
        self.soul = soul


class _SoulData:
    """Internal holder for soul characteristics."""

    def __init__(self, raw: dict[str, Any]) -> None:
        self._raw = raw
        self.characteristics: dict[str, Any] = dict(raw.get("characteristics", {}))

    def set_dynamic_trait(self, key: str, value: Any) -> None:
        traits = self.characteristics.setdefault("dynamic_traits", {})
        traits[key] = value

    def to_dict(self) -> dict[str, Any]:
        return dict(self._raw, characteristics=self.characteristics)


class SessionManager:
    """Session lifecycle manager for soul-based role sessions.

    Supports in-memory operation and optional SQLite persistence for
    cross-process session sharing and restart resilience.

    Usage::

        manager = SessionManager()
        session_id = manager.create_session({"identity": {"role_id": "arch"}})
        role = manager.get_current_role(session_id)
        manager.update_session_trait(session_id, "focus", 0.9)
    """

    _CREATE_TABLE = """
    CREATE TABLE IF NOT EXISTS sessions (
        session_id  TEXT PRIMARY KEY,
        role_id     TEXT NOT NULL,
        soul_json   TEXT NOT NULL
    )
    """

    def __init__(self, storage_path: str | None = None) -> None:
        self._storage_path = storage_path
        self._sessions: dict[str, tuple[str, _SoulData]] = {}  # session_id -> (role_id, soul)

        if storage_path:
            self._init_db()
            self._load_from_db()

    # ------------------------------------------------------------------
    # DB helpers
    # ------------------------------------------------------------------

    def _init_db(self) -> None:
        with sqlite3.connect(self._storage_path) as conn:  # type: ignore[arg-type]
            conn.execute(self._CREATE_TABLE)
            conn.commit()

    def _load_from_db(self) -> None:
        with sqlite3.connect(self._storage_path) as conn:  # type: ignore[arg-type]
            for row in conn.execute("SELECT session_id, role_id, soul_json FROM sessions"):
                sid, role_id, soul_json = row
                raw = json.loads(soul_json)
                self._sessions[sid] = (role_id, _SoulData(raw))

    def _persist_session(self, session_id: str, role_id: str, soul: _SoulData) -> None:
        if not self._storage_path:
            return
        with sqlite3.connect(self._storage_path) as conn:  # type: ignore[arg-type]
            conn.execute(
                "INSERT OR REPLACE INTO sessions (session_id, role_id, soul_json) VALUES (?, ?, ?)",
                (session_id, role_id, json.dumps(soul.to_dict())),
            )
            conn.commit()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def create_session(self, soul_data: dict[str, Any]) -> str:
        """Create a new session from *soul_data* and return the session_id."""
        session_id = str(uuid.uuid4())
        identity = soul_data.get("identity", {})
        role_id = identity.get("role_id", "unknown")
        soul = _SoulData(soul_data)
        self._sessions[session_id] = (role_id, soul)
        self._persist_session(session_id, role_id, soul)
        _log.debug("[SessionManager] created session=%s role_id=%s", session_id, role_id)
        return session_id

    def get_current_role(self, session_id: str) -> RoleSnapshot:
        """Return a :class:`RoleSnapshot` for *session_id*.

        Raises :class:`KeyError` if the session does not exist.
        """
        role_id, soul = self._sessions[session_id]
        return RoleSnapshot(role_id=role_id, soul=soul)

    def update_session_trait(self, session_id: str, key: str, value: Any) -> None:
        """Update a dynamic trait on *session_id*'s soul and persist."""
        role_id, soul = self._sessions[session_id]
        soul.set_dynamic_trait(key, value)
        self._persist_session(session_id, role_id, soul)
        _log.debug("[SessionManager] updated session=%s trait=%s value=%s", session_id, key, value)

    def delete_session(self, session_id: str) -> bool:
        """Remove *session_id*. Returns ``True`` if it existed."""
        existed = session_id in self._sessions
        self._sessions.pop(session_id, None)
        if existed and self._storage_path:
            with sqlite3.connect(self._storage_path) as conn:  # type: ignore[arg-type]
                conn.execute("DELETE FROM sessions WHERE session_id = ?", (session_id,))
                conn.commit()
        return existed
