from typing import Any

from _typeshed import Incomplete

class TraceProvider:
    DB_PATH: Incomplete
    mode: Incomplete
    db_path: Incomplete
    _memory_store: list[dict[str, Any]]
    _lock: Incomplete
    def __init__(self, mode: str = "sqlite") -> None: ...
    def _init_db(self) -> None: ...
    def record_span(
        self,
        trace_id: str,
        span_id: str,
        uri: str,
        status: str,
        duration_ms: float,
        agent_id: str = "UNKNOWN",
        parent_span_id: str | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> None: ...
    def _write_async(
        self,
        trace_id: str,
        span_id: str,
        parent_span_id: str | None,
        agent_id: str,
        uri: str,
        status: str,
        duration_ms: float,
        metadata: dict[str, Any] | None,
    ) -> None: ...
    def _write_sqlite(self, record: dict[str, Any]) -> None: ...

def get_tracer(mode: str | None = None) -> TraceProvider: ...
def reset_tracer() -> None: ...

class _LazyTracerProxy:
    def __getattr__(self, item: str) -> Any: ...

Tracer: _LazyTracerProxy
