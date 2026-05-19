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

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/AGENTS.md
Layer: L1
Summary: @traced decorator — AOP observability wrapper using TraceContext for B-OS domain boundaries.
---

Provides the ``@traced`` decorator that wraps sync and async functions with
distributed-tracing spans.  Works with or without an existing TraceContext —
creating a root trace when none is present and cleaning it up when the
decorated function returns.

Usage::

    from nucleus.Z_Microkernel.organs.traced_decorator import traced

    @traced(domain="D-Gateway")
    async def handle_request(req):
        ...

    @traced                        # bare form also accepted
    def compute_roi(content):
        ...
"""

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Traced_Decorator ≡ AOP_Wrapper
# 内涵 ≝ {traced, _make_sync_wrapper, _make_async_wrapper}
# 外延 ≝ {e | e ∈ nucleus.Z_Microkernel.organs ∧ implements(e, TracedDecorator)}
# 功能 ⊢ {Wrap_Sync, Wrap_Async, Inject_Trace, Log_Entry_Exit}
# =============================================================================

import functools
import inspect
import logging
from collections.abc import Callable
from typing import Any, TypeVar

from nucleus.Z_Spore.interfaces.trace_context import (
    TraceContext,
    TraceSpan,
    clear_trace,
    get_current_trace,
    start_trace,
)

_log = logging.getLogger(__name__)

F = TypeVar("F", bound=Callable[..., Any])


# ---------------------------------------------------------------------------
# Internal wrappers
# ---------------------------------------------------------------------------


def _make_async_wrapper(func: Callable, domain: str) -> Callable:
    """Return an async wrapper that injects a TraceContext span."""

    @functools.wraps(func)
    async def async_wrapper(*args: Any, **kwargs: Any) -> Any:
        ctx: TraceContext | None = get_current_trace()
        owned = False  # did we create the trace? then we must clear it

        if ctx is None:
            span_name = f"{domain}.{func.__name__}" if domain else func.__name__
            ctx = start_trace(name=span_name)
            owned = True

        span: TraceSpan = ctx.add_span(func.__name__, domain=domain or "unknown")
        _log.debug("→ trace[%s] %s.%s enter", ctx.trace_id[:8], domain or "?", func.__name__)

        try:
            result = await func(*args, **kwargs)
            ctx.finish_span(span)
            _log.debug(
                "← trace[%s] %s.%s exit %.1fms",
                ctx.trace_id[:8],
                domain or "?",
                func.__name__,
                span.duration_ms,
            )
            return result
        except Exception:  # noqa: BLE001
            ctx.finish_span(span)
            _log.debug(
                "✗ trace[%s] %s.%s error after %.1fms",
                ctx.trace_id[:8],
                domain or "?",
                func.__name__,
                span.duration_ms,
            )
            raise
        finally:
            if owned:
                clear_trace()

    return async_wrapper


def _make_sync_wrapper(func: Callable, domain: str) -> Callable:
    """Return a sync wrapper that injects a TraceContext span."""

    @functools.wraps(func)
    def sync_wrapper(*args: Any, **kwargs: Any) -> Any:
        ctx: TraceContext | None = get_current_trace()
        owned = False

        if ctx is None:
            span_name = f"{domain}.{func.__name__}" if domain else func.__name__
            ctx = start_trace(name=span_name)
            owned = True

        span: TraceSpan = ctx.add_span(func.__name__, domain=domain or "unknown")
        _log.debug("→ trace[%s] %s.%s enter", ctx.trace_id[:8], domain or "?", func.__name__)

        try:
            result = func(*args, **kwargs)
            ctx.finish_span(span)
            _log.debug(
                "← trace[%s] %s.%s exit %.1fms",
                ctx.trace_id[:8],
                domain or "?",
                func.__name__,
                span.duration_ms,
            )
            return result
        except Exception:  # noqa: BLE001
            ctx.finish_span(span)
            _log.debug(
                "✗ trace[%s] %s.%s error after %.1fms",
                ctx.trace_id[:8],
                domain or "?",
                func.__name__,
                span.duration_ms,
            )
            raise
        finally:
            if owned:
                clear_trace()

    return sync_wrapper


# ---------------------------------------------------------------------------
# Public decorator — supports @traced and @traced(domain="D-X")
# ---------------------------------------------------------------------------


def traced(
    _func: Callable | None = None,
    *,
    domain: str = "",
) -> Callable:
    """Decorate a function with distributed-tracing instrumentation.

    Accepts two calling conventions::

        @traced                        # bare — no parentheses
        def my_func(): ...

        @traced(domain="D-Gateway")   # with keyword arguments
        async def my_handler(): ...

    When the wrapped function is called:

    1. If a :class:`~nucleus.Z_Spore.interfaces.trace_context.TraceContext` is already
       bound to the current context-var, the span is appended to it.
    2. Otherwise a new root trace is created (and cleared on function exit).
    3. Entry/exit are logged at ``DEBUG`` level including elapsed milliseconds.

    Args:
        _func:  The function to wrap (set automatically when decorator is used
                without parentheses).
        domain: Optional domain label (e.g. ``"D-Gateway"``).  Stored as the
                ``domain`` tag on each span.

    Returns:
        The decorated function (or a decorator factory when called with args).
    """

    def decorator(func: Callable) -> Callable:
        if inspect.iscoroutinefunction(func):
            return _make_async_wrapper(func, domain)
        return _make_sync_wrapper(func, domain)

    # @traced — bare, no parentheses
    if _func is not None:
        return decorator(_func)

    # @traced(...) — called with arguments, return the decorator
    return decorator
