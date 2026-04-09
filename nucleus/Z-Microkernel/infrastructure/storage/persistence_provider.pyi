import sqlite3
from queue import Queue
from threading import Event, Lock, Thread
from typing import Any

from _typeshed import Incomplete

from ...utilities.sqlite_utils import create_connection as create_connection
from ...utilities.sqlite_utils import wrap_connection as wrap_connection
from .local_blob_provider import LocalFSBlobPlugin as LocalFSBlobPlugin
from .sqlite_provider import SQLiteRelationalPlugin as SQLiteRelationalPlugin

class AsyncDBQueue:
    db_path: Incomplete
    batch_size: Incomplete
    flush_interval: Incomplete
    _queue: Queue[tuple[str, tuple[Any, ...]]]
    _stop_event: Event
    _worker_thread: Thread
    def __init__(self, db_path: str, batch_size: int = 50, flush_interval: float = 1.0) -> None: ...
    def execute_async(self, sql: str, params: tuple[Any, ...]) -> None: ...
    def _worker_loop(self) -> None: ...
    def _flush_batch(self, batch: list[tuple[str, tuple[Any, ...]]]) -> None: ...
    def shutdown(self) -> None: ...

class PersistenceProvider:
    _async_queues: dict[str, AsyncDBQueue]
    _queue_lock: Lock
    @staticmethod
    def get_connection(db_path: str, timeout: float = 10.0) -> sqlite3.Connection: ...
    @staticmethod
    def get_relational_provider(db_path: str, timeout: float = 10.0) -> SQLiteRelationalPlugin: ...
    @staticmethod
    def get_blob_provider(base_dir: str) -> LocalFSBlobPlugin: ...
    @staticmethod
    def get_async_queue(db_path: str) -> AsyncDBQueue: ...
    @staticmethod
    def reset_queues() -> None: ...
    @staticmethod
    def initialize_db(db_path: str, schema_sql: str) -> None: ...
