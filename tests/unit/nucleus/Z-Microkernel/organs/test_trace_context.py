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

import pytest

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
from nucleus.Z_Microkernel.organs.trace_context import (
    TraceContext,
    TraceContextManager,
)


@pytest.fixture()
def mgr() -> TraceContextManager:
    m = TraceContextManager()
    m.initialize()
    return m


class TestTraceContextDataclass:
    def test_manager_is_not_a_base_membrane_consumer(self, mgr: TraceContextManager):
        assert not isinstance(mgr, BaseMembrane)

    def test_defaults(self):
        ctx = TraceContext(trace_id="t1", span_id="s1")
        assert ctx.sampled is True
        assert ctx.parent_span_id is None
        assert ctx.baggage == {}

    def test_custom_fields(self):
        ctx = TraceContext(
            trace_id="t1", span_id="s1", parent_span_id="p1",
            baggage={"env": "prod"}, sampled=False,
        )
        assert ctx.parent_span_id == "p1"
        assert ctx.sampled is False


class TestCreateTrace:
    def test_unique_ids(self, mgr: TraceContextManager):
        t1 = mgr.create_trace()
        t2 = mgr.create_trace()
        assert t1.trace_id != t2.trace_id
        assert t1.span_id != t2.span_id

    def test_trace_id_length(self, mgr: TraceContextManager):
        ctx = mgr.create_trace()
        assert len(ctx.trace_id) == 32
        assert len(ctx.span_id) == 16


class TestSpanLifecycle:
    def test_create_span(self, mgr: TraceContextManager):
        ctx = mgr.create_trace()
        span = mgr.create_span(ctx, "db.query")
        assert span.operation == "db.query"
        assert span.trace_id == ctx.trace_id
        assert span.parent_span_id == ctx.span_id
        assert span.end_time is None
        assert span.status == "ok"

    def test_end_span_sets_time_and_status(self, mgr: TraceContextManager):
        ctx = mgr.create_trace()
        span = mgr.create_span(ctx, "http.request")
        mgr.end_span(span, status="error")
        assert span.end_time is not None
        assert span.status == "error"

    def test_end_span_default_ok(self, mgr: TraceContextManager):
        ctx = mgr.create_trace()
        span = mgr.create_span(ctx, "compute")
        mgr.end_span(span)
        assert span.status == "ok"


class TestActiveSpans:
    def test_active_spans(self, mgr: TraceContextManager):
        ctx = mgr.create_trace()
        s1 = mgr.create_span(ctx, "op1")
        mgr.create_span(ctx, "op2")
        assert len(mgr.get_active_spans(ctx.trace_id)) == 2
        mgr.end_span(s1)
        assert len(mgr.get_active_spans(ctx.trace_id)) == 1

    def test_active_spans_empty_trace(self, mgr: TraceContextManager):
        assert mgr.get_active_spans("nonexistent") == []


class TestW3CHeaders:
    def test_inject_headers(self, mgr: TraceContextManager):
        ctx = TraceContext(trace_id="a" * 32, span_id="b" * 16, sampled=True)
        headers = mgr.inject_headers(ctx)
        assert "traceparent" in headers
        parts = headers["traceparent"].split("-")
        assert parts[0] == "00"
        assert parts[1] == "a" * 32
        assert parts[2] == "b" * 16
        assert parts[3] == "01"

    def test_inject_unsampled(self, mgr: TraceContextManager):
        ctx = TraceContext(trace_id="a" * 32, span_id="b" * 16, sampled=False)
        headers = mgr.inject_headers(ctx)
        assert headers["traceparent"].endswith("-00")

    def test_inject_with_baggage(self, mgr: TraceContextManager):
        ctx = TraceContext(
            trace_id="a" * 32, span_id="b" * 16,
            baggage={"env": "prod"},
        )
        headers = mgr.inject_headers(ctx)
        assert "tracestate" in headers
        assert "env=prod" in headers["tracestate"]

    def test_extract_headers(self, mgr: TraceContextManager):
        headers = {"traceparent": f"00-{'a' * 32}-{'b' * 16}-01"}
        ctx = mgr.extract_headers(headers)
        assert ctx is not None
        assert ctx.trace_id == "a" * 32
        assert ctx.span_id == "b" * 16
        assert ctx.sampled is True

    def test_extract_missing(self, mgr: TraceContextManager):
        assert mgr.extract_headers({}) is None

    def test_extract_invalid(self, mgr: TraceContextManager):
        assert mgr.extract_headers({"traceparent": "bad"}) is None

    def test_roundtrip(self, mgr: TraceContextManager):
        original = mgr.create_trace()
        original.baggage = {"tenant": "acme"}
        headers = mgr.inject_headers(original)
        restored = mgr.extract_headers(headers)
        assert restored is not None
        assert restored.trace_id == original.trace_id
        assert restored.span_id == original.span_id
        assert restored.baggage["tenant"] == "acme"


class TestTraceTree:
    def test_tree_structure(self, mgr: TraceContextManager):
        ctx = mgr.create_trace()
        s1 = mgr.create_span(ctx, "root_op")
        child_ctx = TraceContext(trace_id=ctx.trace_id, span_id=s1.span_id)
        mgr.create_span(child_ctx, "child_op")
        tree = mgr.get_trace_tree(ctx.trace_id)
        assert tree["trace_id"] == ctx.trace_id
        assert len(tree["roots"]) >= 1

    def test_empty_trace(self, mgr: TraceContextManager):
        tree = mgr.get_trace_tree("nonexistent")
        assert tree["roots"] == []


class TestMembraneContract:
    def test_metadata(self, mgr: TraceContextManager):
        meta = mgr.get_metadata()
        assert meta["organ"] == "TraceContextManager"

    def test_registry_info(self, mgr: TraceContextManager):
        info = mgr.get_registry_info()
        assert "name" in info

    def test_shutdown(self, mgr: TraceContextManager):
        ctx = mgr.create_trace()
        mgr.create_span(ctx, "op")
        mgr.shutdown()
        assert mgr.get_active_spans(ctx.trace_id) == []
