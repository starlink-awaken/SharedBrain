import sqlite3
import os
import threading
from typing import Any, Dict, List, Optional, Tuple, Union
from .storage_exceptions import StorageConnectionError, TransactionFailedError
from ..interfaces.storage.provider import IRelationalProvider
import logging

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
            os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
            conn = sqlite3.connect(self.db_path, timeout=self.timeout)
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA journal_mode=WAL")
            conn.execute("PRAGMA synchronous=NORMAL")
            self._local.conn = conn
        except sqlite3.Error as e:
            raise StorageConnectionError(f"Failed to connect to SQLite at {self.db_path}: {e}")

    def disconnect(self) -> None:
        if hasattr(self._local, "conn") and self._local.conn:
            try:
                self._local.conn.close()
            except sqlite3.Error:
                pass
            finally:
                self._local.conn = None

    def is_healthy(self) -> bool:
        try:
            self.execute("SELECT 1")
            return True
        except Exception:
            return False

    def execute(self, sql: str, params: Union[Tuple, Dict] = ()) -> None:
        conn = self._get_conn()
        try:
            with conn:
                conn.execute(sql, params)
        except sqlite3.Error as e:
            raise TransactionFailedError(f"Execute failed: {e}")

    def execute_many(self, sql: str, params_list: List[Union[Tuple, Dict]]) -> None:
        conn = self._get_conn()
        try:
            with conn:
                conn.executemany(sql, params_list)
        except sqlite3.Error as e:
            raise TransactionFailedError(f"Execute many failed: {e}")

    def query(self, sql: str, params: Union[Tuple, Dict] = ()) -> List[Dict[str, Any]]:
        conn = self._get_conn()
        try:
            cursor = conn.execute(sql, params)
            return [dict(row) for row in cursor.fetchall()]
        except sqlite3.Error as e:
            raise TransactionFailedError(f"Query failed: {e}")

    def query_one(self, sql: str, params: Union[Tuple, Dict] = ()) -> Optional[Dict[str, Any]]:
        conn = self._get_conn()
        try:
            cursor = conn.execute(sql, params)
            row = cursor.fetchone()
            return dict(row) if row else None
        except sqlite3.Error as e:
            raise TransactionFailedError(f"Query one failed: {e}")

    def begin_transaction(self) -> Any:
        return self._get_conn()

