from __future__ import annotations

"""
---
Type: Organ
Status: Active
Layer: D-Excretion
Owner: '@Prime'
Constraint: '[!!] RESOURCE_CLEANUP'
Summary: ArchiveManager — SQLite-backed archive store with TTL and expiry purging
Tags:
- archive
- excretion
- cleanup
Authority: organs/D-Excretion/AGENTS.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Archive Manager ≡ Manager
# 内涵 ≝ {Archive, Manager}
# 外延 ≝ {e | e ∈ D-Excretion ∧ implements(e, ArchiveManager)}
# 功能 ⊢ {Archive_Manager, Init_Archive, Validate_Manager}
# =============================================================================
import json
import logging
import sqlite3
import time
from pathlib import Path

from nucleus.Z_Microkernel.organs.paths import ProjectPaths
from nucleus.Z_Microkernel.utilities.sqlite_utils import managed_connection

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ModuleNotFoundError, ImportError):

    class BaseMembrane:  # type: ignore[no-redef]
        """Minimal stub used when the nucleus is not present."""

        def __init__(self, metadata_path: str = "unknown") -> None:
            self.metadata_path = metadata_path
            self.organ_name = metadata_path.split("/")[-1].replace(".py", "")
            self.organ_id = "stub-id"
            self._status = "active"

        def initialize(self) -> None:
            self._status = "active"

        def shutdown(self) -> None:
            self._status = "inactive"

        def call(self, *a: object, **kw: object) -> dict[str, object]:
            return {}

        @property
        def status(self) -> str:
            return getattr(self, "_status", "inactive")

        @status.setter
        def status(self, v: str) -> None:
            self._status = v


_log = logging.getLogger(__name__)

DEFAULT_DB_PATH = ProjectPaths.get_db_path("excretion", "archives.db")


class ArchiveManager(BaseMembrane):
    """SQLite-backed archive store for the D-Excretion domain.

    Provides key/value archival with optional TTL (time-to-live) semantics,
    expiry-based purging, and listing capabilities.
    """

    def __init__(self, db_path: Path | None = None) -> None:
        super().__init__(metadata_path="organs/D-Excretion/organs/archive_manager.py")
        self.db_path = Path(db_path) if db_path else DEFAULT_DB_PATH
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        return managed_connection(conn)

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS archives (
                    key       TEXT PRIMARY KEY,
                    data      TEXT NOT NULL,
                    created   REAL NOT NULL,
                    expires   REAL          -- NULL means never expires
                )
                """
            )
            conn.commit()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def archive(self, key: str, data: object, ttl: float | None = None) -> None:
        """Store *data* under *key*, optionally expiring after *ttl* seconds."""
        serialised = json.dumps(data)
        now = time.time()
        expires = now + ttl if ttl is not None else None
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO archives (key, data, created, expires)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(key) DO UPDATE SET
                    data    = excluded.data,
                    created = excluded.created,
                    expires = excluded.expires
                """,
                (key, serialised, now, expires),
            )
            conn.commit()
        _log.debug("Archived key=%r ttl=%s", key, ttl)

    def retrieve(self, key: str) -> object | None:
        """Return the archived value for *key*, or ``None`` if absent / expired."""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT data, expires FROM archives WHERE key = ?", (key,)
            ).fetchone()
        if row is None:
            return None
        expires = row["expires"]
        if expires is not None and time.time() > expires:
            _log.debug("Key=%r has expired — returning None", key)
            return None
        return json.loads(row["data"])

    def purge_expired(self) -> int:
        """Delete all records whose TTL has passed. Returns count removed."""
        now = time.time()
        with self._connect() as conn:
            cursor = conn.execute(
                "DELETE FROM archives WHERE expires IS NOT NULL AND expires < ?", (now,)
            )
            conn.commit()
            removed = cursor.rowcount
        _log.info("Purged %d expired archive(s)", removed)
        return removed

    def list_archives(self) -> list[dict]:
        """Return a list of archive metadata dicts (key, created, expires)."""
        now = time.time()
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT key, created, expires FROM archives ORDER BY created DESC"
            ).fetchall()
        return [
            {
                "key": r["key"],
                "created": r["created"],
                "expires": r["expires"],
                "expired": (r["expires"] is not None and r["expires"] < now),
            }
            for r in rows
        ]

    def delete(self, key: str) -> bool:
        """Explicitly delete a single archive. Returns True if a row was removed."""
        with self._connect() as conn:
            cursor = conn.execute("DELETE FROM archives WHERE key = ?", (key,))
            conn.commit()
            return cursor.rowcount > 0
