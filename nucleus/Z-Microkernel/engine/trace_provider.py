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
# Trace Provider ≡ Module
# 内涵 ≝ {Trace, Provider}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, TraceProvider)}
# 功能 ⊢ {Trace_Provider, Init_Trace, Validate_Provider}
# =============================================================================

"""
---
Type: Provider
Status: Active
Layer: L2
Summary: Distributed tracer with optional SQLite persistence for neural trace recording
Owner: bos-core
Version: 1.0.0
---
trace_provider — distributed Tracer with optional SQLite persistence."""

import json
import logging
import os
import sqlite3
import tempfile
import time
from pathlib import Path
from typing import Any

_log = logging.getLogger(__name__)


def _private_db_path() -> str:
    """Return a private 700-permission db path under XDG_RUNTIME_DIR or tempfile."""
    base = Path(os.environ["XDG_RUNTIME_DIR"]) if "XDG_RUNTIME_DIR" in os.environ else Path(tempfile.gettempdir())
    db_dir = base / "sharedbrain_traces"
    db_dir.mkdir(mode=0o700, exist_ok=True)
    return str(db_dir / "traces.db")


_CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS neural_traces (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    trace_id    TEXT NOT NULL,
    span_id     TEXT NOT NULL,
    parent_span_id TEXT,
    uri         TEXT,
    duration_ms REAL,
    status      TEXT,
    metadata    TEXT,
    timestamp   REAL NOT NULL
)
"""


class Tracer:
    """Distributed tracer with optional SQLite persistence.

    Usage (test mode)::

        Tracer.mode = "sqlite"
        Tracer.db_path = _private_db_path()
        Tracer._init_db()
        Tracer.record_span(trace_id=..., span_id=..., uri=..., status="ok")
    """

    # Class-level config — tests set these directly
    mode: str = "noop"  # "noop" | "sqlite"
    db_path: str | None = None

    @classmethod
    def _init_db(cls) -> None:
        """Create the neural_traces table if it doesn't exist."""
        if cls.db_path is None:
            _log.debug("[Tracer] _init_db called but db_path is None — noop")
            return
        with sqlite3.connect(cls.db_path) as conn:
            conn.execute(_CREATE_TABLE_SQL)
            conn.commit()
        _log.debug("[Tracer] neural_traces table initialised at %s", cls.db_path)

    @classmethod
    def record_span(
        cls,
        trace_id: str | None = None,
        span_id: str | None = None,
        parent_span_id: str | None = None,
        uri: str | None = None,
        duration_ms: float | None = None,
        status: str | None = None,
        metadata: dict[str, Any] | None = None,
        **kwargs: Any,
    ) -> None:
        """Record a tracing span. Writes to SQLite when mode == 'sqlite'."""
        _log.debug("[Tracer] record_span trace_id=%s uri=%s status=%s", trace_id, uri, status)
        if cls.mode == "sqlite" and cls.db_path:
            try:
                with sqlite3.connect(cls.db_path) as conn:
                    conn.execute(
                        """INSERT INTO neural_traces
                           (trace_id, span_id, parent_span_id, uri, duration_ms, status, metadata, timestamp)
                           VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                        (
                            trace_id,
                            span_id,
                            parent_span_id,
                            uri,
                            duration_ms,
                            status,
                            json.dumps(metadata or {}),
                            time.time(),
                        ),
                    )
                    conn.commit()
            except (json.JSONDecodeError, ValueError, sqlite3.Error, OSError) as exc:
                _log.warning("[Tracer] SQLite write failed: %s", exc)

    @classmethod
    def start_span(cls, name: str | None = None, **kwargs: Any) -> _NoopSpan:
        return _NoopSpan()

    @classmethod
    def end_span(cls, span: Any = None, **kwargs: Any) -> None:
        pass


class _NoopSpan:
    def __enter__(self) -> _NoopSpan:
        return self

    def __exit__(self, *args: Any) -> None:
        pass
