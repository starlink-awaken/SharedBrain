"""
---
Type: Kernel
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for persistence_provider.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Persistence Provider ≡ Module
# 内涵 ≝ {Persistence, Provider}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, PersistenceProvider)}
# 功能 ⊢ {Persistence_Provider, Init_Persistence, Validate_Provider}
# =============================================================================
# persistence_provider.py
import atexit
import logging
import os
import queue
import sqlite3
import threading

from ...utilities.sqlite_utils import create_connection, wrap_connection
from .local_blob_provider import LocalFSBlobPlugin
from .sqlite_provider import SQLiteRelationalPlugin

_log = logging.getLogger(__name__)


class AsyncDBQueue:
    """异步数据库写入队列。用于处理高频的非关键 INSERT 操作，通过批量写入消除 SQLite 锁竞争。"""

    def __init__(self, db_path: str, batch_size: int = 50, flush_interval: float = 1.0):
        self.db_path = db_path
        self.batch_size = batch_size
        self.flush_interval = flush_interval
        self._queue = queue.Queue()
        self._stop_event = threading.Event()
        self._worker_thread = threading.Thread(target=self._worker_loop, daemon=True)
        self._worker_thread.start()
        atexit.register(self.shutdown)

    def execute_async(self, sql: str, params: tuple):
        """将写入任务放入队列"""
        self._queue.put((sql, params))

    def _worker_loop(self):
        while not self._stop_event.is_set():
            batch = []
            try:
                # 阻塞等待第一个任务，超时则进入下一次循环
                task = self._queue.get(timeout=self.flush_interval)
                batch.append(task)
                # 非阻塞获取后续任务，直到达到 batch_size 或队列为空
                while len(batch) < self.batch_size:
                    try:
                        batch.append(self._queue.get_nowait())
                    except queue.Empty:
                        break

                if batch:
                    self._flush_batch(batch)
            except queue.Empty:
                continue

    def _flush_batch(self, batch: list[tuple[str, tuple]]):
        """批量执行写入"""
        if not batch:
            return

        try:
            conn = PersistenceProvider.get_connection(self.db_path)
            with conn:
                for sql, params in batch:
                    conn.execute(sql, params)
            conn.close()
        except Exception:  # noqa: BLE001
            _log.info("⚠️ [AsyncDBQueue] Failed to flush batch to {self.db_path}: {e}")

    def shutdown(self):
        """停止队列并强制刷入剩余数据"""
        self._stop_event.set()
        if self._worker_thread.is_alive():
            self._worker_thread.join(timeout=2.0)

        # 清空剩余队列
        batch = []
        while not self._queue.empty():
            try:
                batch.append(self._queue.get_nowait())
            except queue.Empty:
                break
        if batch:
            self._flush_batch(batch)


class PersistenceProvider:
    """
    提供标准化的 SQLite 持久化能力。
    强制启用 WAL 模式和 Busy Timeout 以增强并发安全性。
    """

    _async_queues: dict[str, AsyncDBQueue] = {}
    _queue_lock = threading.Lock()

    @staticmethod
    def get_connection(db_path: str, timeout: float = 10.0) -> sqlite3.Connection:
        """[DEPRECATED] 获取底层连接。建议直接使用 get_relational_provider()。"""
        conn = create_connection(db_path, timeout=int(timeout))
        return wrap_connection(conn)  # type: ignore[return-value]

    @staticmethod
    def get_relational_provider(db_path: str, timeout: float = 10.0) -> SQLiteRelationalPlugin:
        """获取通用的 IRelationalProvider 实例"""
        provider = SQLiteRelationalPlugin(db_path, timeout)
        provider.connect()
        return provider

    @staticmethod
    def get_blob_provider(base_dir: str) -> LocalFSBlobPlugin:
        """获取通用的 IBlobProvider 实例"""
        provider = LocalFSBlobPlugin(base_dir)
        provider.connect()
        return provider

    @staticmethod
    def get_async_queue(db_path: str) -> AsyncDBQueue:
        """获取或创建特定数据库的异步写入队列"""
        with PersistenceProvider._queue_lock:
            abs_path = os.path.abspath(db_path)
            if abs_path not in PersistenceProvider._async_queues:
                PersistenceProvider._async_queues[abs_path] = AsyncDBQueue(abs_path)
            return PersistenceProvider._async_queues[abs_path]


    @staticmethod
    def reset_queues():
        """关闭所有异步队列并清空注册表（用于测试隔离）"""
        with PersistenceProvider._queue_lock:
            for queue in PersistenceProvider._async_queues.values():
                try:
                    queue.shutdown()
                except Exception as e:  # noqa: BLE001
                    _log.warning("async queue shutdown failed: %s", e)
            PersistenceProvider._async_queues.clear()

    @staticmethod
    def initialize_db(db_path: str, schema_sql: str) -> None:
        """初始化数据库架构"""
        conn = PersistenceProvider.get_connection(db_path)
        try:
            conn.executescript(schema_sql)
            conn.commit()
        finally:
            conn.close()
