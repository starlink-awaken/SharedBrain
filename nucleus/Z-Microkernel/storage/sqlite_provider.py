from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Sqlite Provider ≡ Module
# 内涵 ≝ {Sqlite, Provider}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, SqliteProvider)}
# 功能 ⊢ {Sqlite_Provider, Init_Sqlite, Validate_Provider}
# =============================================================================

"""
SQLite-based Relational Storage Provider.

Provides a SQLite implementation of the IRelationalProvider interface
for local/single-node storage.

---
Type: Module
Status: ACTIVE
Layer: L1
Authority: conductor/tracks/next_phase_technical_plan_20260317/TECHNICAL_PLAN.md
---
"""


import json
import logging
import sqlite3
from collections.abc import Iterator
from pathlib import Path
from typing import Any

from .interfaces import IRelationalProvider

_log = logging.getLogger(__name__)


class SQLiteRelationalProvider(IRelationalProvider):
    """SQLite-based relational storage provider.

    Implements the IRelationalProvider interface using SQLite as the
    backend. Suitable for local development, testing, and single-node
    deployments.

    Features:
    - Full SQL query support
    - Transaction management
    - Key-value store abstraction on top of SQL
    - Thread-safe connections

    Example:
        provider = SQLiteRelationalProvider(Path("data/app.db"))
        provider.write("config:theme", "dark")
        theme = provider.read("config:theme")
    """

    def __init__(self, db_path: Path, auto_init: bool = True) -> None:
        """Initialize SQLite provider.

        Args:
            db_path: Path to the SQLite database file
            auto_init: If True, automatically create required tables
        """
        self._db_path = db_path
        self._db_path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(str(db_path), check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._in_transaction = False

        if auto_init:
            self._init_schema()

        _log.info(f"[SQLiteProvider] Initialized: {db_path}")

    def _init_schema(self) -> None:
        """Initialize database schema."""
        self._conn.executescript("""
            CREATE TABLE IF NOT EXISTS kv_store (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE INDEX IF NOT EXISTS idx_kv_store_key ON kv_store(key);
        """)
        self._conn.commit()

    # =========================================================================
    # IStorageProvider interface
    # =========================================================================

    def read(self, key: str) -> Any | None:
        """Read value by key from kv_store table."""
        cursor = self._conn.execute("SELECT value FROM kv_store WHERE key = ?", (key,))
        row = cursor.fetchone()
        if row is None:
            return None

        # Try to parse as JSON, fall back to raw string
        value = row["value"]
        try:
            return json.loads(value)
        except (json.JSONDecodeError, TypeError):
            return value

    def write(self, key: str, value: Any) -> bool:
        """Write value to kv_store table."""
        # Serialize value to JSON string
        if isinstance(value, str):
            serialized = value
        else:
            serialized = json.dumps(value)

        try:
            self._conn.execute(
                """
                INSERT INTO kv_store (key, value, updated_at)
                VALUES (?, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(key) DO UPDATE SET
                    value = excluded.value,
                    updated_at = CURRENT_TIMESTAMP
                """,
                (key, serialized),
            )
            self._conn.commit()
            return True
        except sqlite3.Error as e:
            _log.error(f"[SQLiteProvider] Write failed for key '{key}': {e}")
            return False

    def delete(self, key: str) -> bool:
        """Delete value by key from kv_store table."""
        try:
            self._conn.execute("DELETE FROM kv_store WHERE key = ?", (key,))
            self._conn.commit()
            return True
        except sqlite3.Error as e:
            _log.error(f"[SQLiteProvider] Delete failed for key '{key}': {e}")
            return False

    def scan(self, prefix: str) -> Iterator[tuple[str, Any]]:
        """Scan keys with prefix."""
        cursor = self._conn.execute(
            "SELECT key, value FROM kv_store WHERE key LIKE ? ORDER BY key",
            (prefix + "%",),
        )

        for row in cursor:
            key = row["key"]
            value = row["value"]
            try:
                parsed = json.loads(value)
            except (json.JSONDecodeError, TypeError):
                parsed = value
            yield (key, parsed)

    def exists(self, key: str) -> bool:
        """Check if key exists."""
        cursor = self._conn.execute("SELECT 1 FROM kv_store WHERE key = ? LIMIT 1", (key,))
        return cursor.fetchone() is not None

    def close(self) -> None:
        """Close database connection."""
        if self._conn:
            self._conn.close()
            self._conn = None
            _log.info(f"[SQLiteProvider] Closed: {self._db_path}")

    # =========================================================================
    # IRelationalProvider interface
    # =========================================================================

    def query(self, sql: str, params: tuple = ()) -> list[dict]:
        """Execute SQL query and return results as list of dicts."""
        try:
            cursor = self._conn.execute(sql, params)
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
        except sqlite3.Error as e:
            _log.error(f"[SQLiteProvider] Query failed: {e}\nSQL: {sql}")
            return []

    def execute(self, sql: str, params: tuple = ()) -> int:
        """Execute SQL statement and return affected row count."""
        try:
            cursor = self._conn.execute(sql, params)
            if not self._in_transaction:
                self._conn.commit()
            return cursor.rowcount
        except sqlite3.Error as e:
            _log.error(f"[SQLiteProvider] Execute failed: {e}\nSQL: {sql}")
            return 0

    def execute_script(self, script: str) -> bool:
        """Execute multiple SQL statements."""
        try:
            self._conn.executescript(script)
            if not self._in_transaction:
                self._conn.commit()
            return True
        except sqlite3.Error as e:
            _log.error(f"[SQLiteProvider] Script execution failed: {e}")
            return False

    def begin_transaction(self) -> None:
        """Begin a database transaction."""
        self._conn.execute("BEGIN")
        self._in_transaction = True

    def commit(self) -> None:
        """Commit the current transaction."""
        self._conn.commit()
        self._in_transaction = False

    def rollback(self) -> None:
        """Rollback the current transaction."""
        self._conn.rollback()
        self._in_transaction = False

    def __repr__(self) -> str:
        return f"SQLiteRelationalProvider(db_path={self._db_path})"
