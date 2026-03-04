# persistence_provider.py
import sqlite3
import os
from typing import Optional

class PersistenceProvider:
    """
    提供标准化的 SQLite 持久化能力。
    强制启用 WAL 模式和 Busy Timeout 以增强并发安全性。
    """

    @staticmethod
    def get_connection(db_path: str, timeout: float = 5.0) -> sqlite3.Connection:
        """获取启用了 WAL 模式的数据库连接"""
        # 确保父目录存在
        os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)
        
        conn = sqlite3.connect(db_path, timeout=timeout)
        conn.row_factory = sqlite3.Row
        
        # 强制启用 WAL 模式 (Write-Ahead Logging)
        # 允许读写并发，极大提升多 Agent 场景下的稳定性
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA synchronous=NORMAL")
        
        return conn

    @staticmethod
    def initialize_db(db_path: str, schema_sql: str) -> None:
        """初始化数据库架构"""
        with sqlite3.connect(db_path) as conn:
            conn.execute("PRAGMA journal_mode=WAL")
            conn.executescript(schema_sql)
            conn.commit()
