from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-GN01-01_differentiation_protocol.md
Layer: L3
---
"""

"""
---
Type: Interface
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/AGENTS.md
Layer: L1
Summary: Distributed trace context — X-Trace-ID propagation across B-OS components. (M8/WS-P)
---

Distributed trace context for B-OS.

Provides:
- ``TraceSpan``      — individual span with timing and tags
- ``TraceContext``   — collection of spans under a single trace ID
- ``start_trace``   — begin a new trace (stores in ContextVar)
- ``get_current_trace`` — retrieve the active trace
- ``clear_trace``   — remove the active trace from context
"""

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# TraceContext ≡ Module
# 内涵 ≝ {TraceSpan, TraceContext, start_trace, get_current_trace, clear_trace}
# 外延 ≝ {e | e ∈ nucleus.interfaces ∧ implements(e, TraceContext)}
# 功能 ⊢ {Propagate_Trace_ID, Record_Spans, Serialize_Header}
# =============================================================================

import time
import uuid
from contextvars import ContextVar
from dataclasses import dataclass, field

_current_trace: ContextVar[TraceContext | None] = ContextVar("_current_trace", default=None)


@dataclass
class TraceSpan:
    """A single named unit of work within a trace."""

    span_id: str
    name: str
    started_at: float
    ended_at: float | None = None
    tags: dict[str, str] = field(default_factory=dict)

    @property
    def duration_ms(self) -> float:
        """Elapsed duration in milliseconds; 0.0 if span not yet finished."""
        if self.ended_at is None:
            return 0.0
        return (self.ended_at - self.started_at) * 1000


@dataclass
class TraceContext:
    """A distributed trace: one trace_id, many spans."""

    trace_id: str
    root_span: str
    spans: list[TraceSpan] = field(default_factory=list)

    # ------------------------------------------------------------------
    # Span management
    # ------------------------------------------------------------------

    def add_span(self, name: str, **tags: str) -> TraceSpan:
        """Create a new span and append it to this trace."""
        span = TraceSpan(
            span_id=str(uuid.uuid4())[:8],
            name=name,
            started_at=time.monotonic(),
            tags=dict(tags),
        )
        self.spans.append(span)
        return span

    def finish_span(self, span: TraceSpan) -> None:
        """Mark a span as finished by recording its end time."""
        span.ended_at = time.monotonic()

    # ------------------------------------------------------------------
    # Header serialisation
    # ------------------------------------------------------------------

    def to_header(self) -> str:
        """Serialize to ``X-Trace-ID`` header value: ``trace_id:root_span``."""
        return f"{self.trace_id}:{self.root_span}"

    @classmethod
    def from_header(cls, header: str) -> TraceContext:
        """Deserialize from an ``X-Trace-ID`` header value."""
        parts = header.split(":", 1)
        trace_id = parts[0] if parts else str(uuid.uuid4())
        root = parts[1] if len(parts) > 1 else "unknown"
        return cls(trace_id=trace_id, root_span=root)


# ---------------------------------------------------------------------------
# ContextVar helpers
# ---------------------------------------------------------------------------


def get_current_trace() -> TraceContext | None:
    """Return the trace bound to the current async/thread context, or None."""
    return _current_trace.get()


def start_trace(name: str = "root") -> TraceContext:
    """Start a new trace context and bind it to the current context.

    Args:
        name: Label for the root span (default: ``"root"``).

    Returns:
        The newly created :class:`TraceContext`.
    """
    ctx = TraceContext(trace_id=str(uuid.uuid4()), root_span=name)
    _current_trace.set(ctx)
    return ctx


def clear_trace() -> None:
    """Remove the active trace from the current async/thread context."""
    _current_trace.set(None)
