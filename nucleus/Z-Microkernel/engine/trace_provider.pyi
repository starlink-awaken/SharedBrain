from typing import Any

class Tracer:
    mode: str
    db_path: str | None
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
    ) -> None: ...
    @classmethod
    def start_span(cls, name: str | None = None, **kwargs: Any) -> _NoopSpan: ...
    @classmethod
    def end_span(cls, span: Any = None, **kwargs: Any) -> None: ...

class _NoopSpan:
    def __enter__(self) -> _NoopSpan: ...
    def __exit__(self, *args: Any) -> None: ...
