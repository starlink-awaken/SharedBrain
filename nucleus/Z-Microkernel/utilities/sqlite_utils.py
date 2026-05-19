from __future__ import annotations

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 0.0.0
Owner: '@Sisyphus'
Layer: L0-L2
Constraint: "[!!] AUTO_ADDED_METADATA"
Summary: 'Auto-added metadata for nucleus/Z-Microkernel/shared/sqlite_utils.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Sqlite Utils ≡ Module
# 内涵 ≝ {Sqlite, Utils}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, SqliteUtils)}
# 功能 ⊢ {Sqlite_Utils, Init_Sqlite, Validate_Utils}
# =============================================================================


"""
SQLite utilities - Shared connection creation and management.
"""
import sqlite3
from collections.abc import Generator
from contextlib import contextmanager
from typing import Any

SQLiteError = sqlite3.Error


class ManagedSQLiteConnection:
    """Proxy a SQLite connection with deterministic context-manager close semantics."""

    def __init__(self, conn: sqlite3.Connection):
        object.__setattr__(self, "_conn", conn)

    def __getattr__(self, name: str) -> Any:
        return getattr(self._conn, name)

    def __setattr__(self, name: str, value: Any) -> None:
        setattr(self._conn, name, value)

    def __enter__(self) -> sqlite3.Connection:
        return self._conn

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        if exc_type is None:
            self._conn.commit()
        else:
            self._conn.rollback()
        self._conn.close()

    def close(self) -> None:
        self._conn.close()


def create_connection(
    db_path: str,
    timeout: int = 30,
    busy_timeout: int = 30000,
    journal_mode: str = "DELETE",
    synchronous: str = "NORMAL",
) -> sqlite3.Connection:
    """
    Create a SQLite connection with optimized PRAGMA settings.

    Args:
        db_path: Path to the SQLite database file.  May be a plain file path,
                 ``:memory:``, or a SQLite URI (``file:...?...``).  URIs are
                 detected automatically and passed with ``uri=True``.
        timeout: Connection timeout in seconds
        busy_timeout: Busy timeout in milliseconds
        journal_mode: Journal mode (DELETE, WAL, MEMORY, etc.)
        synchronous: Synchronous mode (OFF, NORMAL, FULL, EXTRA)

    Returns:
        Configured sqlite3.Connection
    """
    # SQLite URI strings start with "file:" — pass them through the URI
    # interface so that parameters such as ``?mode=memory&cache=shared`` work.
    use_uri = db_path.startswith("file:")
    conn = sqlite3.connect(db_path, timeout=timeout, uri=use_uri)
    conn.execute(f"PRAGMA busy_timeout={busy_timeout}")
    conn.execute(f"PRAGMA journal_mode={journal_mode}")
    conn.execute(f"PRAGMA synchronous={synchronous}")
    conn.row_factory = sqlite3.Row
    return conn


def create_connection_ro(
    db_path: str,
    timeout: int = 30,
) -> sqlite3.Connection:
    """
    Create a read-only SQLite connection.

    Args:
        db_path: Path to the SQLite database file
        timeout: Connection timeout in seconds

    Returns:
        Read-only sqlite3.Connection
    """
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True, timeout=timeout)
    conn.row_factory = sqlite3.Row
    return conn


class ConnectionContext:
    """Context manager for SQLite connections."""

    def __init__(self, db_path: str, **kwargs: Any):
        self.db_path = db_path
        self.kwargs = kwargs
        self.conn: sqlite3.Connection | None = None

    def __enter__(self) -> sqlite3.Connection:
        self.conn = create_connection(self.db_path, **self.kwargs)
        return self.conn

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        if self.conn:
            self.conn.close()


@contextmanager
def managed_connection(conn: sqlite3.Connection) -> Generator[sqlite3.Connection]:
    """Wrap a SQLite connection with commit/rollback semantics and guaranteed close."""
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def wrap_connection(conn: sqlite3.Connection) -> ManagedSQLiteConnection:
    """Return a context-manager-safe proxy around a SQLite connection."""
    return ManagedSQLiteConnection(conn)
