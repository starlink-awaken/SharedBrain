from __future__ import annotations

"""
---
Type: Provider
Status: Active
Layer: L2
Summary: SQLite-backed relational storage provider implementing IRelationalProvider
Owner: bos-core
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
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
import logging
import os
import sqlite3
import threading
from contextlib import contextmanager
from typing import Any

from nucleus.Z_Spore.interfaces.storage import IRelationalProvider

from .storage_exceptions import StorageConnectionError, TransactionFailedError

_log = logging.getLogger(__name__)


class SQLiteRelationalPlugin(IRelationalProvider):
    """
    底层基于 SQLite 的 IRelationalProvider 实现。
    替代原有直接暴露的 PersistenceProvider，封装方言和特定异常。
    """

    def __init__(self, db_path: str, timeout: float = 10.0):
        self.db_path = os.path.abspath(db_path)
        self.timeout = timeout
        self._local = threading.local()

    def _get_conn(self) -> sqlite3.Connection:
        if not hasattr(self._local, "conn") or self._local.conn is None:
            self.connect()
        return self._local.conn

    def connect(self) -> None:
        try:
            try:
                os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
            except OSError as e:
                _log.warning(
                    "db directory creation failed: %s", e
                )  # May fail in test environments with read-only BOS_ROOT

            # Integrity guard: detect and recover from corrupted DB files
            if self.db_path != ":memory:" and os.path.exists(self.db_path):
                try:
                    _probe = sqlite3.connect(self.db_path, timeout=5)
                    result = _probe.execute("PRAGMA integrity_check;").fetchone()
                    _probe.close()
                    if result is None or result[0] != "ok":
                        _bak = self.db_path + ".corrupted.bak"
                        os.replace(self.db_path, _bak)
                except sqlite3.DatabaseError:
                    _bak = self.db_path + ".corrupted.bak"
                    try:
                        os.replace(self.db_path, _bak)
                    except OSError as e:
                        _log.warning("corrupted db backup failed: %s", e)

            conn = sqlite3.connect(self.db_path, timeout=self.timeout)
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA journal_mode=WAL")
            conn.execute("PRAGMA synchronous=NORMAL")
            self._local.conn = conn
        except sqlite3.Error as e:
            raise StorageConnectionError(
                f"Failed to connect to SQLite at {self.db_path}: {e}"
            ) from e

    def disconnect(self) -> None:
        if hasattr(self._local, "conn") and self._local.conn:
            try:
                self._local.conn.close()
            except sqlite3.Error as e:
                _log.warning("db connection close failed: %s", e)
            finally:
                self._local.conn = None

    def is_healthy(self) -> bool:
        try:
            self.execute("SELECT 1")
            return True
        except sqlite3.Error:
            return False

    def execute(self, sql: str, params: tuple | dict = ()) -> None:
        conn = self._get_conn()
        try:
            with conn:
                conn.execute(sql, params)
        except sqlite3.Error as e:
            raise TransactionFailedError(f"Execute failed: {e}") from e

    def execute_many(self, sql: str, params_list: list[tuple | dict]) -> None:
        conn = self._get_conn()
        try:
            with conn:
                conn.executemany(sql, params_list)
        except sqlite3.Error as e:
            raise TransactionFailedError(f"Execute many failed: {e}") from e

    def query(self, sql: str, params: tuple | dict = ()) -> list[dict[str, Any]]:
        conn = self._get_conn()
        try:
            cursor = conn.execute(sql, params)
            return [dict(row) for row in cursor.fetchall()]
        except sqlite3.Error as e:
            raise TransactionFailedError(f"Query failed: {e}") from e

    def query_one(self, sql: str, params: tuple | dict = ()) -> dict[str, Any] | None:
        conn = self._get_conn()
        try:
            cursor = conn.execute(sql, params)
            row = cursor.fetchone()
            return dict(row) if row else None
        except sqlite3.Error as e:
            raise TransactionFailedError(f"Query one failed: {e}") from e

    def begin_transaction(self) -> Any:
        @contextmanager
        def _transaction() -> Any:
            conn = self._get_conn()
            try:
                yield conn
                conn.commit()
            except Exception:
                conn.rollback()
                raise
            finally:
                try:
                    conn.close()
                except sqlite3.Error as e:
                    _log.warning("db connection close failed: %s", e)
                finally:
                    self._local.conn = None

        return _transaction()
