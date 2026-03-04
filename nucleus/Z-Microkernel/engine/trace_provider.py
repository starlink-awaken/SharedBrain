# trace_provider.py
import sqlite3
import time
import os
import queue
import threading
from typing import Dict, Any, Optional
from nucleus.Z_Microkernel.engine.persistence_provider import PersistenceProvider

class TraceProvider:
    """
    全链路神经追踪存储 (Traceability Provider)。
    支持 InMemory (高速缓冲) 与 SQLite (持久化) 分层存储。
    """
    
    DB_PATH = "organs/D-Memory/data/traces.db"
    
    def __init__(self, mode: str = "sqlite"):
        self.mode = mode
        self._memory_store = []
        self._lock = threading.Lock()
        
        self.db_path = os.path.abspath(os.path.join(os.environ.get("BOS_ROOT", "."), self.DB_PATH))
        if self.mode == "sqlite":
            self._init_db()
            
    def _init_db(self):
        schema = """
        CREATE TABLE IF NOT EXISTS neural_traces (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            trace_id TEXT NOT NULL,
            span_id TEXT NOT NULL,
            parent_span_id TEXT,
            agent_id TEXT,
            uri TEXT NOT NULL,
            status TEXT NOT NULL,
            duration_ms REAL NOT NULL,
            timestamp REAL NOT NULL,
            metadata TEXT
        );
        CREATE INDEX IF NOT EXISTS idx_trace_id ON neural_traces(trace_id);
        """
        PersistenceProvider.initialize_db(self.db_path, schema)

    def record_span(self, trace_id: str, span_id: str, uri: str, status: str, duration_ms: float, agent_id: str = "UNKNOWN", parent_span_id: Optional[str] = None, metadata: Optional[Dict] = None):
        """记录一个调用跨度"""
        record = {
            "trace_id": trace_id,
            "span_id": span_id,
            "parent_span_id": parent_span_id,
            "agent_id": agent_id,
            "uri": uri,
            "status": status,
            "duration_ms": duration_ms,
            "timestamp": time.time(),
            "metadata": metadata or {}
        }
        
        if self.mode == "memory":
            with self._lock:
                self._memory_store.append(record)
                # 简单的大小限制
                if len(self._memory_store) > 10000:
                    self._memory_store = self._memory_store[-5000:]
        else:
            # 异步/批处理写入在生产环境中更佳，此处为原型简化为直接写入
            self._write_sqlite(record)

    def _write_sqlite(self, record: dict):
        import json
        try:
            conn = PersistenceProvider.get_connection(self.db_path)
            with conn:
                conn.execute(
                    """
                    INSERT INTO neural_traces 
                    (trace_id, span_id, parent_span_id, agent_id, uri, status, duration_ms, timestamp, metadata)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        record["trace_id"], 
                        record["span_id"], 
                        record["parent_span_id"], 
                        record["agent_id"], 
                        record["uri"], 
                        record["status"], 
                        record["duration_ms"], 
                        record["timestamp"],
                        json.dumps(record["metadata"])
                    )
                )
        except Exception as e:
            if os.environ.get("BOS_DEBUG"):
                print(f"⚠️ [TraceProvider] Failed to record span: {e}")
        finally:
            if 'conn' in locals():
                conn.close()

# 全局单例
Tracer = TraceProvider(mode=os.environ.get("BOS_TRACE_MODE", "sqlite"))
