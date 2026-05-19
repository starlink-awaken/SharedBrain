from __future__ import annotations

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


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Logging Context ≡ Module
# 内涵 ≝ {Logging, Context}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, LoggingContext)}
# 功能 ⊢ {Logging_Context, Init_Logging, Validate_Context}
# =============================================================================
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
        """Inject correlation IDs into *record* and allow it unconditionally.

        Sets ``record.request_id`` and ``record.session_id`` from the current
        :mod:`contextvars` context.  The method always returns ``True`` so
        every record is passed through; it never raises.

        Args:
            record: The log record to annotate.

        Returns:
            Always ``True`` — this filter never suppresses records.

        Raises:
            No exceptions raised.
        """
        record.request_id = _request_id.get("")
        record.session_id = _session_id.get("")
        return True


@contextmanager
def log_context(
    request_id: str = "",
    session_id: str = "",
) -> Generator[None]:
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


_installed_loggers: set[str] = set()


def get_logger(name: str) -> logging.Logger:
    """Return a logger with the CorrelationFilter installed (idempotent).

    Installs :class:`CorrelationFilter` on the named logger if not already
    present. Subsequent calls with the same *name* are O(1) no-ops because
    ``_installed_loggers`` caches the result.

    Args:
        name: Logger name, conventionally ``__name__`` of the calling module.

    Returns:
        A :class:`logging.Logger` that injects ``request_id`` and
        ``session_id`` into every :class:`logging.LogRecord`.

    Raises:
        No exceptions raised.
    """
    logger = logging.getLogger(name)
    if name not in _installed_loggers:
        if not any(isinstance(f, CorrelationFilter) for f in logger.filters):
            logger.addFilter(CorrelationFilter())
        _installed_loggers.add(name)
    return logger


def get_request_id() -> str:
    """Return the current request ID (empty string if none set)."""
    return _request_id.get("")


def get_session_id() -> str:
    """Return the current session ID (empty string if none set)."""
    return _session_id.get("")
