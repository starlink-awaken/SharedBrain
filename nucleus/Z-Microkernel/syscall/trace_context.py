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
# Trace Context ≡ Module
# 内涵 ≝ {Trace, Context}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, TraceContext)}
# 功能 ⊢ {Trace_Context, Init_Trace, Validate_Context}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: syscall
# status: active
# ---
"""W3C-compatible distributed trace context for B-OS pipelines.

Provides :class:`TraceContext` and helpers for propagating trace/span IDs
through the Hatcher → Worker → EventBus pipeline.  Uses only stdlib
(``uuid``, ``threading``) — no external dependencies.

Thread-local storage allows implicit propagation: set the current trace
at the entry point and downstream helpers (e.g. ``stream_worker_event``)
pick it up automatically.
"""


import threading
import uuid
from dataclasses import dataclass, field

# ---------------------------------------------------------------------------
# W3C Trace Context constants
# ---------------------------------------------------------------------------
_W3C_VERSION = "00"
_TRACEPARENT_KEY = "traceparent"

# ---------------------------------------------------------------------------
# Thread-local storage
# ---------------------------------------------------------------------------
_thread_local = threading.local()


def get_current_trace() -> TraceContext | None:
    """Return the :class:`TraceContext` bound to the calling thread, or *None*."""
    return getattr(_thread_local, "trace_context", None)


def set_current_trace(ctx: TraceContext | None) -> None:
    """Bind *ctx* as the active trace for the calling thread."""
    _thread_local.trace_context = ctx


# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class TraceContext:
    """Immutable distributed-trace context.

    Attributes:
        trace_id:       128-bit hex string (32 chars) identifying the whole trace.
        span_id:        64-bit hex string (16 chars) identifying this span.
        parent_span_id: ``span_id`` of the parent span, or *None* for root.
        baggage:        Arbitrary key/value pairs propagated across boundaries.
    """

    trace_id: str = field(default_factory=lambda: uuid.uuid4().hex)
    span_id: str = field(default_factory=lambda: uuid.uuid4().hex[:16])
    parent_span_id: str | None = None
    baggage: dict[str, str] = field(default_factory=dict)


# ---------------------------------------------------------------------------
# Factory helpers
# ---------------------------------------------------------------------------


def new_trace(baggage: dict[str, str] | None = None) -> TraceContext:
    """Create a **root** trace context (no parent)."""
    return TraceContext(baggage=baggage or {})


def child_span(parent: TraceContext) -> TraceContext:
    """Derive a child span that inherits *parent*'s ``trace_id`` and baggage."""
    return TraceContext(
        trace_id=parent.trace_id,
        parent_span_id=parent.span_id,
        baggage=dict(parent.baggage),
    )


# ---------------------------------------------------------------------------
# W3C traceparent serialisation
# ---------------------------------------------------------------------------
_TRACE_FLAGS = "01"  # sampled


def trace_header(ctx: TraceContext) -> dict[str, str]:
    """Serialise *ctx* into a W3C ``traceparent`` header dict.

    Format: ``{version}-{trace_id}-{span_id}-{trace_flags}``
    See https://www.w3.org/TR/trace-context/#traceparent-header
    """
    value = f"{_W3C_VERSION}-{ctx.trace_id}-{ctx.span_id}-{_TRACE_FLAGS}"
    return {_TRACEPARENT_KEY: value}


def from_header(headers: dict[str, str]) -> TraceContext | None:
    """Parse a W3C ``traceparent`` header into a :class:`TraceContext`.

    Returns *None* when *headers* lacks a valid ``traceparent`` entry.
    """
    raw = headers.get(_TRACEPARENT_KEY)
    if raw is None:
        return None
    parts = raw.split("-")
    if len(parts) < 4:
        return None
    _version, trace_id, span_id, _flags = parts[0], parts[1], parts[2], parts[3]
    if len(trace_id) != 32 or len(span_id) != 16:
        return None
    return TraceContext(trace_id=trace_id, span_id=span_id)
