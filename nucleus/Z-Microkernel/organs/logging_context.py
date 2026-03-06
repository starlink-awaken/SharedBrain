"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Architect'
Layer: Z-Microkernel
Authority: AGENTS.md
Summary: "Structured logging with correlation IDs for B-OS request tracing"
---
"""

import contextvars
import logging
from collections.abc import Generator
from contextlib import contextmanager

__all__ = ["log_context", "get_logger", "get_request_id", "get_session_id", "CorrelationFilter"]

_request_id: contextvars.ContextVar[str] = contextvars.ContextVar("request_id", default="")
_session_id: contextvars.ContextVar[str] = contextvars.ContextVar("session_id", default="")


class CorrelationFilter(logging.Filter):
    """Injects ``request_id`` and ``session_id`` into every log record.

    Attach to a handler or logger so that all log output emitted within a
    :func:`log_context` block is tagged with the current correlation IDs::

        handler.addFilter(CorrelationFilter())
    """

    def filter(self, record: logging.LogRecord) -> bool:  # noqa: A003
        record.request_id = _request_id.get("")
        record.session_id = _session_id.get("")
        return True


@contextmanager
def log_context(
    request_id: str = "",
    session_id: str = "",
) -> Generator[None, None, None]:
    """Context manager that sets correlation IDs for the duration of the block.

    IDs are stored in :mod:`contextvars` so they are thread-safe and
    async-safe; nested calls create a fresh scope that restores the outer
    values on exit.

    Example::

        with log_context(request_id="req-123", session_id="sess-456"):
            logger.info("Processing request")   # record gets both IDs
    """
    req_token = _request_id.set(request_id)
    sess_token = _session_id.set(session_id)
    try:
        yield
    finally:
        _request_id.reset(req_token)
        _session_id.reset(sess_token)


def get_logger(name: str) -> logging.Logger:
    """Return a logger with a :class:`CorrelationFilter` attached.

    The filter is added only once even if :func:`get_logger` is called
    multiple times for the same logger name.
    """
    logger = logging.getLogger(name)
    # Avoid duplicate filters when called multiple times for the same logger.
    if not any(isinstance(f, CorrelationFilter) for f in logger.filters):
        logger.addFilter(CorrelationFilter())
    return logger


def get_request_id() -> str:
    """Return the current request ID (empty string if none set)."""
    return _request_id.get("")


def get_session_id() -> str:
    """Return the current session ID (empty string if none set)."""
    return _session_id.get("")
