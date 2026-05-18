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
# layer: microkernel
# status: active
# ---

import time
import uuid
from dataclasses import dataclass, field
from typing import Any


@dataclass
class TraceContext:
    trace_id: str
    span_id: str
    parent_span_id: str | None = None
    baggage: dict = field(default_factory=dict)
    sampled: bool = True


@dataclass
class Span:
    span_id: str
    trace_id: str
    parent_span_id: str | None
    operation: str
    start_time: float
    end_time: float | None = None
    tags: dict = field(default_factory=dict)
    status: str = "ok"


class TraceContextManager:
    """W3C-compatible distributed trace context propagation."""

    def __init__(self) -> None:
        self.status = "CREATED"
        self._spans: dict[str, list[Span]] = {}  # trace_id -> spans

    # -- BaseMembrane abstract methods --

    def initialize(self) -> None:
        self.status = "RUNNING"

    def shutdown(self) -> None:
        self._spans.clear()
        self.status = "STOPPED"

    def validate_access(self, operation: str, context: dict[str, Any]) -> bool:
        return True

    def get_metadata(self) -> dict[str, Any]:
        return {"organ": "TraceContextManager", "domain": "Z-Microkernel"}

    def get_registry_info(self) -> dict[str, Any]:
        return {"name": "trace_context_manager", "version": "1.0.0"}

    # -- Public API --

    def create_trace(self) -> TraceContext:
        return TraceContext(
            trace_id=uuid.uuid4().hex,
            span_id=uuid.uuid4().hex[:16],
        )

    def create_span(self, ctx: TraceContext, operation: str) -> Span:
        span = Span(
            span_id=uuid.uuid4().hex[:16],
            trace_id=ctx.trace_id,
            parent_span_id=ctx.span_id,
            operation=operation,
            start_time=time.time(),
        )
        self._spans.setdefault(ctx.trace_id, []).append(span)
        return span

    def end_span(self, span: Span, status: str = "ok") -> None:
        span.end_time = time.time()
        span.status = status

    def inject_headers(self, ctx: TraceContext) -> dict:
        version = "00"
        trace_flags = "01" if ctx.sampled else "00"
        traceparent = f"{version}-{ctx.trace_id}-{ctx.span_id}-{trace_flags}"
        headers: dict[str, str] = {"traceparent": traceparent}
        if ctx.baggage:
            pairs = ",".join(f"{k}={v}" for k, v in ctx.baggage.items())
            headers["tracestate"] = pairs
        return headers

    def extract_headers(self, headers: dict) -> TraceContext | None:
        tp = headers.get("traceparent")
        if not tp:
            return None
        parts = tp.split("-")
        if len(parts) != 4:
            return None
        _, trace_id, span_id, trace_flags = parts
        baggage: dict[str, str] = {}
        ts = headers.get("tracestate")
        if ts:
            for pair in ts.split(","):
                if "=" in pair:
                    k, v = pair.split("=", 1)
                    baggage[k.strip()] = v.strip()
        return TraceContext(
            trace_id=trace_id,
            span_id=span_id,
            sampled=trace_flags == "01",
            baggage=baggage,
        )

    def get_active_spans(self, trace_id: str) -> list[Span]:
        return [
            s for s in self._spans.get(trace_id, []) if s.end_time is None
        ]

    def get_trace_tree(self, trace_id: str) -> dict:
        spans = self._spans.get(trace_id, [])
        by_id: dict[str, dict] = {}
        for s in spans:
            by_id[s.span_id] = {
                "span_id": s.span_id,
                "operation": s.operation,
                "status": s.status,
                "start_time": s.start_time,
                "end_time": s.end_time,
                "children": [],
            }
        roots: list[dict] = []
        for s in spans:
            node = by_id[s.span_id]
            if s.parent_span_id and s.parent_span_id in by_id:
                by_id[s.parent_span_id]["children"].append(node)
            else:
                roots.append(node)
        return {"trace_id": trace_id, "roots": roots}
