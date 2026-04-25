"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Architect'
Layer: L3
Summary: 'Universal Storage DAL: Abstract provider interface for relational, KV, and blob storage.'
---
"""

from __future__ import annotations

import logging
import os
import sqlite3
from abc import ABC, abstractmethod
from typing import Any

_log = logging.getLogger(__name__)

# Re-export sqlite3 exception types so consumers don't need direct sqlite3 imports
SQLiteError = sqlite3.Error
SQLiteOperationalError = sqlite3.OperationalError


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
    def execute(self, sql: str, params: tuple = ()) -> Any:
        pass

    @abstractmethod
    def fetch_all(self, sql: str, params: tuple = ()) -> list[dict[str, Any]]:
        pass

    @abstractmethod
    def fetch_one(self, sql: str, params: tuple = ()) -> dict[str, Any] | None:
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
    def __init__(self, db_path: str):
        self.db_path = db_path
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
            timeout=30.0,
            check_same_thread=check_same_thread,
        )
        conn.execute("PRAGMA journal_mode=WAL")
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

    def execute_write(self, sql: str, params: tuple = ()) -> Any:
        """Execute a write statement (INSERT/UPDATE/DELETE) with auto-commit."""
        self.connect()
        with self._conn:  # type: ignore
            return self._conn.execute(sql, params)  # type: ignore

    def execute(self, sql: str, params: tuple = ()) -> Any:
        self.connect()
        return self._conn.execute(sql, params)  # type: ignore

    def fetch_all(self, sql: str, params: tuple = ()) -> list[dict[str, Any]]:
        self.connect()
        cursor = self._conn.execute(sql, params)  # type: ignore
        return [dict(row) for row in cursor.fetchall()]

    def fetch_one(self, sql: str, params: tuple = ()) -> dict[str, Any] | None:
        self.connect()
        cursor = self._conn.execute(sql, params)  # type: ignore
        row = cursor.fetchone()
        return dict(row) if row else None


# ── File Blob Implementation ────────────────────────────────────────────────


class FileBlobProvider(IBlobProvider):
    def __init__(self, root_dir: str):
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
