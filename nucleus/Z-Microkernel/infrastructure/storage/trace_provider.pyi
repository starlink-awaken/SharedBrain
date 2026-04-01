from typing import Any

from _typeshed import Incomplete

from nucleus.Z_Microkernel.infrastructure.storage.persistence_provider import (
    PersistenceProvider as PersistenceProvider,
)
from nucleus.Z_Microkernel.organs.paths import ProjectPaths as ProjectPaths

class TraceProvider:
    DB_PATH: Incomplete
    mode: Incomplete
    db_path: Incomplete
    def __init__(self, mode: str = "sqlite") -> None: ...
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
    ): ...

def get_tracer(mode: str | None = None) -> TraceProvider: ...
def reset_tracer() -> None: ...

class _LazyTracerProxy:
    def __getattr__(self, item: str) -> Any: ...

Tracer: Incomplete
