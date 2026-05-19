from __future__ import annotations

"""
---
Type: Kernel
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for trace_provider.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Trace Provider ≡ Module
# 内涵 ≝ {Trace, Provider}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, TraceProvider)}
# 功能 ⊢ {Trace_Provider, Init_Trace, Validate_Provider}
# =============================================================================
# trace_provider.py
import logging
import os
import threading
import time
from typing import Any

from nucleus.Z_Microkernel.infrastructure.storage.persistence_provider import PersistenceProvider
from nucleus.Z_Microkernel.organs.paths import ProjectPaths

_log = logging.getLogger(__name__)


class TraceProvider:
    """
    全链路神经追踪存储 (Traceability Provider)。
    支持 InMemory (高速缓冲) 与 SQLite (持久化) 分层存储。
    """

    DB_PATH = str(ProjectPaths.get_db_path("memory", "traces.db"))

    def __init__(self, mode: str = "sqlite"):
        self.mode = mode
        self._memory_store = []
        self._lock = threading.Lock()

        self.db_path = str(ProjectPaths.get_db_path("memory", "traces.db"))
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
        -- 优化查询性能：针对 trace_id 和 timestamp 的复合索引
        CREATE INDEX IF NOT EXISTS idx_trace_composite ON neural_traces(trace_id, timestamp);
        CREATE INDEX IF NOT EXISTS idx_timestamp ON neural_traces(timestamp);
        """
        PersistenceProvider.initialize_db(self.db_path, schema)

    def record_span(
        self,
        trace_id: str,
        span_id: str,
        uri: str,
        status: str,
        duration_ms: float,
        agent_id: str = "UNKNOWN",
        parent_span_id: str | None = None,
        metadata: dict | None = None,
    ):
        """记录一个调用跨度"""
        _log.debug("DEBUG Tracer: %s, %s", self.mode, self.db_path)
        if self.mode == "memory":
            record = {
                "trace_id": trace_id,
                "span_id": span_id,
                "parent_span_id": parent_span_id,
                "agent_id": agent_id,
                "uri": uri,
                "status": status,
                "duration_ms": duration_ms,
                "timestamp": time.time(),
                "metadata": metadata or {},
            }
            with self._lock:
                self._memory_store.append(record)
                if len(self._memory_store) > 10000:
                    self._memory_store = self._memory_store[-5000:]
        else:
            # 性能调优：使用异步队列批量写入
            self._write_async(
                trace_id, span_id, parent_span_id, agent_id, uri, status, duration_ms, metadata
            )

    def _write_async(
        self, trace_id, span_id, parent_span_id, agent_id, uri, status, duration_ms, metadata
    ):
        import json

        sql = """
            INSERT INTO neural_traces
            (trace_id, span_id, parent_span_id, agent_id, uri, status, duration_ms, timestamp, metadata)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        params = (
            trace_id,
            span_id,
            parent_span_id,
            agent_id,
            uri,
            status,
            duration_ms,
            time.time(),
            json.dumps(metadata or {}),
        )
        queue = PersistenceProvider.get_async_queue(self.db_path)
        queue.execute_async(sql, params)

    def _write_sqlite(self, record: dict):
        """(已废弃) 保留以兼容旧调用，内部重定向至异步"""
        self._write_async(
            record["trace_id"],
            record["span_id"],
            record["parent_span_id"],
            record["agent_id"],
            record["uri"],
            record["status"],
            record["duration_ms"],
            record["metadata"],
        )


_tracer_lock = threading.Lock()
_default_tracer: TraceProvider | None = None


def get_tracer(mode: str | None = None) -> TraceProvider:
    """Return the process-wide tracer, creating it lazily on first use."""
    global _default_tracer
    if _default_tracer is None:
        with _tracer_lock:
            if _default_tracer is None:
                _default_tracer = TraceProvider(
                    mode=mode or os.environ.get("BOS_TRACE_MODE", "sqlite")
                )
    return _default_tracer


def reset_tracer() -> None:
    """Reset the cached tracer so tests can rebind it to a fresh BOS_ROOT."""
    global _default_tracer
    with _tracer_lock:
        _default_tracer = None


class _LazyTracerProxy:
    """Backward-compatible proxy that defers tracer creation until first access."""

    def __getattr__(self, item: str) -> Any:
        return getattr(get_tracer(), item)


# 全局惰性代理，避免导入阶段触碰真实 SQLite
Tracer = _LazyTracerProxy()
