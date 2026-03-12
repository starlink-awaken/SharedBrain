from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Persistence Provider ≡ Module
# 内涵 ≝ {Persistence, Provider}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, PersistenceProvider)}
# 功能 ⊢ {Persistence_Provider, Init_Persistence, Validate_Provider}
# =============================================================================

"""
---
Type: Provider
Status: Active
Layer: L2
Summary: Stub async SQLite write queue provider used by the distributed Tracer engine
Owner: bos-core
Version: 1.0.0
---
persistence_provider — stub for async SQLite write queue used by Tracer."""

import contextlib
import logging
import sqlite3
from collections.abc import Generator

_log = logging.getLogger(__name__)

class _NoopQueue:
    """A no-op async queue — writes are synchronous in the stub Tracer."""

    def shutdown(self) -> None:
        """Flush/shutdown the queue (no-op — Tracer writes are already synchronous)."""
        _log.debug("[PersistenceProvider] queue.shutdown() called — no-op")

    def put(self, *args, **kwargs) -> None:
        pass

    def join(self) -> None:
        pass

_queues: dict[str, _NoopQueue] = {}
_MEMORY_CONNECTIONS: dict[str, sqlite3.Connection] = {}

class PersistenceProvider:
    """Minimal stub persistence provider."""

    @staticmethod
    def get_async_queue(db_path: str | None) -> _NoopQueue:
        """Return (or create) a queue handle for the given db_path."""
        key = db_path or "__default__"
        if key not in _queues:
            _queues[key] = _NoopQueue()
        return _queues[key]

    @staticmethod
    def initialize_db(db_path: str, schema_sql: str) -> None:
        """Create the database and run the schema SQL if needed."""
        if db_path == ":memory:":
            # Keep a persistent connection for in-memory DBs — closing it destroys the schema.
            conn = sqlite3.connect(":memory:", check_same_thread=False)
            conn.executescript(schema_sql)
            _MEMORY_CONNECTIONS[db_path] = conn
            _log.debug("[PersistenceProvider] initialize_db(:memory:) — persistent connection retained")
            return
        with sqlite3.connect(db_path) as conn:
            conn.executescript(schema_sql)
            conn.commit()
        _log.debug("[PersistenceProvider] initialize_db(%s)", db_path)

    @staticmethod
    @contextlib.contextmanager
    def get_connection(db_path: str) -> Generator[sqlite3.Connection]:
        """Context manager that yields a SQLite connection."""
        if db_path == ":memory:" and db_path in _MEMORY_CONNECTIONS:
            # Re-use the persistent in-memory connection (closing it would destroy the DB).
            yield _MEMORY_CONNECTIONS[db_path]
            return
        conn = sqlite3.connect(db_path)
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()

    @staticmethod
    def flush_all() -> None:
        """Flush all pending writes (no-op in stub mode)."""
        _log.debug("[PersistenceProvider] flush_all() — no-op")
