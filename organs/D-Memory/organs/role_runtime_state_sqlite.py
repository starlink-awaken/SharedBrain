from __future__ import annotations

"""
---
Type: Organ
Layer: L4
Domain: D-Memory
Status: ACTIVE
Updated: 2026-03-08
Authority: 5
Keywords: [role, runtime, state, sqlite, persistence]
---
"""

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# SQLiteRoleStateStore ≡ Organ
# 内涵 ≝ {role_id, state_json, created_at, updated_at}
# 外延 ≝ {s | s ∈ D-Memory ∧ sqlite_state(s, Role)}
# 功能 ⊢ {SaveState, LoadState, DeleteState, ListStates, UpdateState}
# =============================================================================

import json
import logging
import sqlite3
import threading
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from organs.D_Memory.organs.role_runtime_state import RoleRuntimeState, RoleRuntimeStateStorage

try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):
    BaseMembrane = object  # type: ignore[misc,assignment]

_log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# SQLiteRoleStateStore
# ---------------------------------------------------------------------------


class SQLiteRoleStateStore(RoleRuntimeStateStorage, BaseMembrane):
    """SQLite-backed role runtime state store.

    Extends :class:`RoleRuntimeStateStorage` with a dict-based API so callers
    can persist arbitrary state payloads without constructing a full
    :class:`RoleRuntimeState` object.

    Schema::

        CREATE TABLE role_states (
            role_id    TEXT PRIMARY KEY,
            state_json TEXT NOT NULL,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )

    DB path (default): ``data/db/organs/memory/role_state.db``
    resolved relative to ``$BOS_ROOT`` (or ``.`` if unset).
    """

    _DEFAULT_DB: str = "data/db/organs/memory/role_state.db"
    _lock: threading.Lock = threading.Lock()

    def __init__(self, db_path: str | None = None) -> None:
        super().__init__()
        import os

        root = os.environ.get("BOS_ROOT", ".")
        resolved = db_path or self._DEFAULT_DB
        self._db_path = str(Path(root) / resolved)
        Path(self._db_path).parent.mkdir(parents=True, exist_ok=True)
        self._init_db()
        _log.debug("[SQLiteRoleStateStore] db=%s", self._db_path)

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(self._db_path, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS role_states (
                    role_id    TEXT PRIMARY KEY,
                    state_json TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )
            conn.commit()

    @staticmethod
    def _now() -> str:
        return datetime.now(UTC).isoformat()

    # ------------------------------------------------------------------
    # Dict-based public API
    # ------------------------------------------------------------------

    def save_state(self, role_id: str, state: dict[str, Any]) -> bool:
        """Persist *state* dict for *role_id* (upsert)."""
        now = self._now()
        state_json = json.dumps(state, default=str)
        with self._lock, self._connect() as conn:
            conn.execute(
                """
                INSERT INTO role_states (role_id, state_json, created_at, updated_at)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(role_id) DO UPDATE SET
                    state_json = excluded.state_json,
                    updated_at = excluded.updated_at
                """,
                (role_id, state_json, now, now),
            )
            conn.commit()
        return True

    def load_state(self, role_id: str) -> dict[str, Any] | None:
        """Return the stored state dict or *None* if not found."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT state_json FROM role_states WHERE role_id = ?", (role_id,)
            ).fetchone()
        return json.loads(row["state_json"]) if row else None

    def delete_state(self, role_id: str) -> bool:
        """Remove the stored state for *role_id*. Returns ``True`` if deleted."""
        with self._lock, self._connect() as conn:
            res = conn.execute(
                "DELETE FROM role_states WHERE role_id = ?", (role_id,)
            )
            conn.commit()
        return res.rowcount > 0

    def list_states(self) -> list[str]:
        """Return all stored role_id values in alphabetical order."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT role_id FROM role_states ORDER BY role_id"
            ).fetchall()
        return [row["role_id"] for row in rows]

    def update_state(self, role_id: str, partial: dict[str, Any]) -> bool:
        """Shallow-merge *partial* into the existing state (no-op if absent)."""
        existing = self.load_state(role_id)
        if existing is None:
            return False
        existing.update(partial)
        return self.save_state(role_id, existing)

    def list_states_by_pattern(self, pattern: str) -> list[str]:
        """Return role_ids matching a SQL LIKE *pattern* (e.g. ``"worker-%"``)."""
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT role_id FROM role_states WHERE role_id LIKE ? ORDER BY role_id",
                (pattern,),
            ).fetchall()
        return [row["role_id"] for row in rows]

    # ------------------------------------------------------------------
    # RoleRuntimeStateStorage interface (base-class compliance)
    # ------------------------------------------------------------------

    def get(self, role_id: str) -> RoleRuntimeState | None:
        """Load and deserialise a :class:`RoleRuntimeState` or *None*."""
        data = self.load_state(role_id)
        if data is None:
            return None
        return RoleRuntimeState.from_dict(data)

    def save(self, state: RoleRuntimeState) -> bool:
        """Serialise and persist *state*."""
        return self.save_state(state.role_id, state.to_dict())

    def delete(self, role_id: str) -> bool:
        """Delegate to :meth:`delete_state`."""
        return self.delete_state(role_id)

    def get_version(self, role_id: str) -> int:
        """Return the ``version`` field from the stored state, or ``0``."""
        data = self.load_state(role_id)
        return int(data.get("version", 0)) if data else 0
