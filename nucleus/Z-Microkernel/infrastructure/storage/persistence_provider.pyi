import sqlite3

from _typeshed import Incomplete

from ...utilities.sqlite_utils import create_connection as create_connection
from ...utilities.sqlite_utils import wrap_connection as wrap_connection
from .local_blob_provider import LocalFSBlobPlugin as LocalFSBlobPlugin
from .sqlite_provider import SQLiteRelationalPlugin as SQLiteRelationalPlugin

class AsyncDBQueue:
    db_path: Incomplete
    batch_size: Incomplete
    flush_interval: Incomplete
    def __init__(self, db_path: str, batch_size: int = 50, flush_interval: float = 1.0) -> None: ...
    def execute_async(self, sql: str, params: tuple): ...
    def shutdown(self) -> None: ...

class PersistenceProvider:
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
