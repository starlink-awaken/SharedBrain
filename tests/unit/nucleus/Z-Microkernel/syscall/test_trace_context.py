from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Trace Context ≡ Test
# 内涵 ≝ {Test, Trace, Context}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestTraceContext)}
# 功能 ⊢ {Test_Trace, Trace_Context, Context_Init}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: test
# status: active
# ---
"""Tests for distributed trace context propagation.

Covers :mod:`nucleus.Z_Microkernel.syscall.trace_context` (dataclass,
factories, W3C header round-trip, thread-local storage) **and** verifies
that :func:`stream_worker_event` auto-attaches ``trace_id`` when a trace
is active.
"""


import threading
import uuid

import pytest

from nucleus.Z_Microkernel.syscall.trace_context import (
    TraceContext,
    child_span,
    from_header,
    get_current_trace,
    new_trace,
    set_current_trace,
    trace_header,
)
from organs.D_Execution.organs.engine.event_bus import EventBus
from organs.D_Execution.organs.engine.worker_events import (
    WorkerEventType,
    stream_worker_event,
)

# ── Fixtures ──────────────────────────────────────────────────────────────────


@pytest.fixture(autouse=True)
def _clean_trace():
    """Reset thread-local trace before and after every test."""
    set_current_trace(None)
    yield
    set_current_trace(None)


@pytest.fixture(autouse=True)
def _reset_event_bus():
    """Ensure a fresh EventBus singleton for every test."""
    EventBus.reset_instance()
    yield
    EventBus.reset_instance()


# ── TraceContext dataclass ────────────────────────────────────────────────────


class TestNewTrace:
    """new_trace() factory."""

    def test_generates_valid_uuid_hex_trace_id(self) -> None:
        ctx = new_trace()
        # 32-char lowercase hex → valid uuid4 hex
        assert len(ctx.trace_id) == 32
        uuid.UUID(ctx.trace_id, version=4)

    def test_span_id_is_16_hex_chars(self) -> None:
        ctx = new_trace()
        assert len(ctx.span_id) == 16
        int(ctx.span_id, 16)  # must be valid hex

    def test_root_trace_has_no_parent(self) -> None:
        ctx = new_trace()
        assert ctx.parent_span_id is None

    def test_baggage_defaults_to_empty(self) -> None:
        ctx = new_trace()
        assert ctx.baggage == {}

    def test_baggage_is_propagated(self) -> None:
        ctx = new_trace(baggage={"tenant": "acme"})
        assert ctx.baggage == {"tenant": "acme"}


# ── child_span ────────────────────────────────────────────────────────────────


class TestChildSpan:
    """child_span() inherits trace_id, sets parent, new span_id."""

    def test_preserves_trace_id(self) -> None:
        parent = new_trace()
        child = child_span(parent)
        assert child.trace_id == parent.trace_id

    def test_new_span_id(self) -> None:
        parent = new_trace()
        child = child_span(parent)
        assert child.span_id != parent.span_id
        assert len(child.span_id) == 16

    def test_parent_span_id_set(self) -> None:
        parent = new_trace()
        child = child_span(parent)
        assert child.parent_span_id == parent.span_id

    def test_baggage_copied(self) -> None:
        parent = new_trace(baggage={"k": "v"})
        child = child_span(parent)
        assert child.baggage == {"k": "v"}
        # mutation isolation
        child.baggage["extra"] = "yes"
        assert "extra" not in parent.baggage


# ── W3C trace_header / from_header round-trip ─────────────────────────────────


class TestTraceHeader:
    """W3C traceparent serialisation."""

    def test_produces_w3c_format(self) -> None:
        ctx = new_trace()
        hdr = trace_header(ctx)
        value = hdr["traceparent"]
        parts = value.split("-")
        assert len(parts) == 4
        version, tid, sid, flags = parts
        assert version == "00"
        assert tid == ctx.trace_id
        assert sid == ctx.span_id
        assert flags == "01"

    def test_round_trip(self) -> None:
        original = new_trace()
        hdr = trace_header(original)
        restored = from_header(hdr)
        assert restored is not None
        assert restored.trace_id == original.trace_id
        assert restored.span_id == original.span_id

    def test_from_header_returns_none_on_missing(self) -> None:
        assert from_header({}) is None

    def test_from_header_returns_none_on_malformed(self) -> None:
        assert from_header({"traceparent": "bad"}) is None

    def test_from_header_returns_none_on_wrong_lengths(self) -> None:
        assert from_header({"traceparent": "00-short-ab-01"}) is None


# ── Thread-local get/set ──────────────────────────────────────────────────────


class TestThreadLocal:
    """get_current_trace / set_current_trace thread-local storage."""

    def test_default_is_none(self) -> None:
        assert get_current_trace() is None

    def test_set_and_get(self) -> None:
        ctx = new_trace()
        set_current_trace(ctx)
        assert get_current_trace() is ctx

    def test_clear(self) -> None:
        set_current_trace(new_trace())
        set_current_trace(None)
        assert get_current_trace() is None

    def test_isolation_across_threads(self) -> None:
        """Trace set in main thread must not leak into a child thread."""
        ctx = new_trace()
        set_current_trace(ctx)
        child_saw: list[TraceContext | None] = []

        def _worker() -> None:
            child_saw.append(get_current_trace())

        t = threading.Thread(target=_worker)
        t.start()
        t.join()
        assert child_saw == [None]


# ── stream_worker_event trace propagation ─────────────────────────────────────


class TestStreamWorkerEventTracePropagation:
    """Verify trace_id is auto-attached to worker lifecycle events."""

    def test_includes_trace_id_when_trace_active(self) -> None:
        ctx = new_trace()
        set_current_trace(ctx)

        bus = EventBus.get_instance()
        ev = stream_worker_event(bus, WorkerEventType.worker_spawned, "w-tr")

        assert ev.payload["trace_id"] == ctx.trace_id

    def test_no_trace_id_when_no_trace(self) -> None:
        bus = EventBus.get_instance()
        ev = stream_worker_event(bus, WorkerEventType.worker_started, "w-nt")

        assert "trace_id" not in ev.payload
