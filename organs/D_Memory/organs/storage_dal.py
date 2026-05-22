from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Architect'
Layer: L3
Summary: 'Universal Storage DAL: Abstract provider interface for relational, KV, and blob storage.'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Storage Dal ≡ Module
# 内涵 ≝ {Storage, Dal}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, StorageDal)}
# 功能 ⊢ {Storage_Dal, Init_Storage, Validate_Dal}
# =============================================================================



import logging
import os
import sqlite3
from abc import ABC, abstractmethod
from typing import TypeAlias

_log = logging.getLogger(__name__)

# Re-export sqlite3 exception types so consumers don't need direct sqlite3 imports
SQLiteError = sqlite3.Error
SQLiteOperationalError = sqlite3.OperationalError

SQLParam: TypeAlias = str | int | float | bytes | None
SQLParams: TypeAlias = tuple[SQLParam, ...]
RowData: TypeAlias = dict[str, object]


class IStorageProvider(ABC):
    """Base interface for all storage providers."""

    @abstractmethod
    def connect(self) -> None:
        pass

    @abstractmethod
    def disconnect(self) -> None:
        pass


class IRelationalProvider(IStorageProvider):
    """Interface for relational (SQL) storage."""

    @abstractmethod
    def execute(self, sql: str, params: SQLParams = ()) -> sqlite3.Cursor:
        pass

    @abstractmethod
    def fetch_all(self, sql: str, params: SQLParams = ()) -> list[RowData]:
        pass

    @abstractmethod
    def fetch_one(self, sql: str, params: SQLParams = ()) -> RowData | None:
        pass


class IBlobProvider(IStorageProvider):
    """Interface for blob (File/Object) storage."""

    @abstractmethod
    def put(self, key: str, data: bytes) -> None:
        pass

    @abstractmethod
    def get(self, key: str) -> bytes | None:
        pass

    @abstractmethod
    def delete(self, key: str) -> None:
        pass


# ── SQLite Implementation ───────────────────────────────────────────────────


class SQLiteRelationalProvider(IRelationalProvider):
    def __init__(
        self,
        db_path: str,
        *,
        journal_mode: str = "WAL",
        synchronous: str | None = None,
        busy_timeout_ms: int = 30000,
        foreign_keys: bool = True,
        timeout: float = 30.0,
    ) -> None:
        self.db_path = db_path
        self._journal_mode = journal_mode
        self._synchronous = synchronous
        self._busy_timeout_ms = busy_timeout_ms
        self._foreign_keys = foreign_keys
        self._timeout = timeout
        self._conn: sqlite3.Connection | None = None

    def __enter__(self) -> SQLiteRelationalProvider:
        self.connect()
        return self

    def __exit__(self, _exc_type: object, _exc: object, _tb: object) -> None:
        self.disconnect()

    def __del__(self) -> None:
        try:
            self.disconnect()
        except (AttributeError, sqlite3.Error):
            # Destructor path must never raise.
            pass

    def open_connection(self, *, check_same_thread: bool = True) -> sqlite3.Connection:
        db_dir = os.path.dirname(self.db_path)
        if db_dir:
            os.makedirs(db_dir, exist_ok=True)

        conn = sqlite3.connect(
            self.db_path,
            timeout=self._timeout,
            check_same_thread=check_same_thread,
        )
        conn.execute(f"PRAGMA busy_timeout={self._busy_timeout_ms}")
        conn.execute(f"PRAGMA journal_mode={self._journal_mode}")
        conn.execute(f"PRAGMA foreign_keys={'ON' if self._foreign_keys else 'OFF'}")
        if self._synchronous is not None:
            conn.execute(f"PRAGMA synchronous={self._synchronous}")
        conn.row_factory = sqlite3.Row
        return conn

    def connect(self) -> None:
        if not self._conn:
            self._conn = self.open_connection(check_same_thread=False)

    def disconnect(self) -> None:
        if self._conn:
            try:
                self._conn.close()
            finally:
                self._conn = None

    def _require_connection(self) -> sqlite3.Connection:
        self.connect()
        conn = self._conn
        if conn is None:
            msg = "SQLite provider connection is unavailable after connect()"
            raise RuntimeError(msg)
        return conn

    def execute_write(self, sql: str, params: SQLParams = ()) -> sqlite3.Cursor:
        """Execute a write statement (INSERT/UPDATE/DELETE) with auto-commit."""
        conn = self._require_connection()
        with conn:
            return conn.execute(sql, params)

    @staticmethod
    def _should_autocommit(sql: str) -> bool:
        statement = sql.lstrip().split(None, 1)
        if not statement:
            return False

        first_token = statement[0].upper()
        return first_token not in {
            "BEGIN",
            "COMMIT",
            "EXPLAIN",
            "PRAGMA",
            "ROLLBACK",
            "SAVEPOINT",
            "SELECT",
            "WITH",
        }

    def execute(self, sql: str, params: SQLParams = ()) -> sqlite3.Cursor:
        """Execute SQL and auto-commit storage-changing statements."""
        conn = self._require_connection()
        cursor = conn.execute(sql, params)
        if self._should_autocommit(sql) and conn.in_transaction:
            conn.commit()
        return cursor

    def fetch_all(self, sql: str, params: SQLParams = ()) -> list[RowData]:
        conn = self._require_connection()
        cursor = conn.execute(sql, params)
        return [dict(row) for row in cursor.fetchall()]

    def fetch_one(self, sql: str, params: SQLParams = ()) -> RowData | None:
        conn = self._require_connection()
        cursor = conn.execute(sql, params)
        row = cursor.fetchone()
        return dict(row) if row else None


# ── File Blob Implementation ────────────────────────────────────────────────


class FileBlobProvider(IBlobProvider):
    def __init__(self, root_dir: str) -> None:
        self.root_dir = root_dir

    def connect(self) -> None:
        os.makedirs(self.root_dir, exist_ok=True)

    def disconnect(self) -> None:
        pass

    def put(self, key: str, data: bytes) -> None:
        self.connect()
        path = os.path.join(self.root_dir, key)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            f.write(data)

    def get(self, key: str) -> bytes | None:
        path = os.path.join(self.root_dir, key)
        if not os.path.exists(path):
            return None
        with open(path, "rb") as f:
            return f.read()

    def delete(self, key: str) -> None:
        path = os.path.join(self.root_dir, key)
        if os.path.exists(path):
            os.remove(path)
