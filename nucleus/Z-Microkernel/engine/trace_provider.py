"""Stub trace_provider — no-op Tracer for environments where tracing is unavailable."""
import logging

_log = logging.getLogger(__name__)


class Tracer:
    """No-op distributed tracer stub."""

    @staticmethod
    def record_span(
        trace_id=None,
        span_id=None,
        parent_span_id=None,
        uri=None,
        duration_ms=None,
        status=None,
        metadata=None,
        **kwargs,
    ) -> None:
        _log.debug("[Tracer stub] record_span trace_id=%s uri=%s", trace_id, uri)

    @staticmethod
    def start_span(name=None, **kwargs):
        return _NoopSpan()

    @staticmethod
    def end_span(span=None, **kwargs) -> None:
        pass


class _NoopSpan:
    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass
