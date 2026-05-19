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
# Test M8 Observability ≡ Test
# 内涵 ≝ {Test, M8, Observability}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestM8Observability)}
# 功能 ⊢ {Test_M8, M8_Observability, Observability_Init}
# =============================================================================


from tests.unit.bootstrap import ensure_project_root_on_sys_path

ensure_project_root_on_sys_path()

"""
Tests for Workstream P: Performance & Observability (M8/WS-P).

Covers:
- TraceContext / TraceSpan (trace_context module)
- LatencyWindow / SLODashboard (slo_dashboard module)
"""

import time
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]

import pytest

from nucleus.Z_Spore.interfaces.trace_context import (
    TraceContext,
    TraceSpan,
    clear_trace,
    get_current_trace,
    start_trace,
)
from organs.D_Monitoring.slo_dashboard import (
    LatencyWindow,
    SLODashboard,
    get_slo_dashboard,
)

# =============================================================================
# TraceContext tests
# =============================================================================


class TestStartTrace:
    def test_start_trace_creates_context(self) -> None:
        """start_trace() must return a TraceContext with a non-empty UUID trace_id."""
        ctx = start_trace("test_root")
        assert isinstance(ctx, TraceContext)
        assert ctx.trace_id  # non-empty string
        assert len(ctx.trace_id) == 36  # standard UUID4 format
        clear_trace()

    def test_start_trace_sets_context_var(self) -> None:
        """start_trace() must bind the context to the ContextVar."""
        ctx = start_trace("bound_check")
        assert get_current_trace() is ctx
        clear_trace()

    def test_clear_trace_removes_context(self) -> None:
        """clear_trace() must set ContextVar to None."""
        start_trace("to_clear")
        clear_trace()
        assert get_current_trace() is None


class TestTraceContextHeaderSerde:
    def test_trace_to_header(self) -> None:
        """to_header() must serialise to 'trace_id:root_span' format."""
        ctx = TraceContext(trace_id="abc-123", root_span="my_root")
        assert ctx.to_header() == "abc-123:my_root"

    def test_trace_from_header(self) -> None:
        """from_header() must parse trace_id and root_span correctly."""
        ctx = TraceContext.from_header("deadbeef-0000:api_handler")
        assert ctx.trace_id == "deadbeef-0000"
        assert ctx.root_span == "api_handler"

    def test_trace_from_header_single_part(self) -> None:
        """from_header() with no colon must default root_span to 'unknown'."""
        ctx = TraceContext.from_header("only-trace-id")
        assert ctx.trace_id == "only-trace-id"
        assert ctx.root_span == "unknown"

    def test_trace_to_from_header_roundtrip(self) -> None:
        """Serialise then deserialise must reproduce the same IDs."""
        original = TraceContext(trace_id="round-trip-id", root_span="handler")
        restored = TraceContext.from_header(original.to_header())
        assert restored.trace_id == original.trace_id
        assert restored.root_span == original.root_span


class TestTraceSpans:
    def test_trace_add_span(self) -> None:
        """add_span() must append a TraceSpan to context.spans."""
        ctx = TraceContext(trace_id="t1", root_span="root")
        span = ctx.add_span("db_query", table="users")
        assert span in ctx.spans
        assert span.name == "db_query"
        assert span.tags == {"table": "users"}

    def test_trace_finish_span_duration_positive(self) -> None:
        """finish_span() must result in duration_ms > 0."""
        ctx = TraceContext(trace_id="t2", root_span="root")
        span = ctx.add_span("slow_op")
        time.sleep(0.005)  # 5 ms
        ctx.finish_span(span)
        assert span.duration_ms > 0

    def test_span_duration_ms_zero_if_not_finished(self) -> None:
        """duration_ms must be 0.0 for an unfinished span."""
        span = TraceSpan(span_id="s1", name="pending", started_at=time.monotonic())
        assert span.duration_ms == 0.0


# =============================================================================
# LatencyWindow tests
# =============================================================================


class TestLatencyWindow:
    def test_latency_window_percentile_p50(self) -> None:
        """p50 of [1,2,3,4,5] must be the median = 3.0."""
        w = LatencyWindow(name="test_op")
        for v in [1.0, 2.0, 3.0, 4.0, 5.0]:
            w.record(v)
        assert w.p50 == pytest.approx(3.0)

    def test_latency_window_p99_single_sample(self) -> None:
        """p99 of a single sample must equal that sample."""
        w = LatencyWindow(name="single")
        w.record(42.0)
        assert w.p99 == pytest.approx(42.0)

    def test_latency_window_empty_returns_zero(self) -> None:
        """All percentile methods must return 0.0 on an empty window."""
        w = LatencyWindow(name="empty")
        assert w.p50 == 0.0
        assert w.p95 == 0.0
        assert w.p99 == 0.0

    def test_latency_window_count(self) -> None:
        """count must reflect the number of recorded samples."""
        w = LatencyWindow(name="counter_check")
        assert w.count == 0
        w.record(10.0)
        w.record(20.0)
        assert w.count == 2

    def test_latency_window_p95_boundary(self) -> None:
        """p95 of 100 sequential values [1..100] must be ≥ 95."""
        w = LatencyWindow(name="boundary")
        for i in range(1, 101):
            w.record(float(i))
        assert w.p95 >= 95.0


# =============================================================================
# SLODashboard tests
# =============================================================================


class TestSLODashboard:
    def test_slo_dashboard_record_increments_count(self) -> None:
        """Recording observations must increment the window's count."""
        dash = SLODashboard()
        dash.record("api_call", 12.5)
        dash.record("api_call", 15.0)
        window = dash.get_window("api_call")
        assert window is not None
        assert window.count == 2

    def test_slo_dashboard_summary_keys(self) -> None:
        """summary() must return a dict with p50, p95, p99, count for each op."""
        dash = SLODashboard()
        dash.record("op_a", 10.0)
        dash.record("op_b", 20.0)
        summary = dash.summary()
        for op in ("op_a", "op_b"):
            assert op in summary
            assert set(summary[op].keys()) == {"p50", "p95", "p99", "count"}

    def test_slo_dashboard_render_panel_has_header(self) -> None:
        """render_panel() output must contain the 'SLO DASHBOARD' header line."""
        dash = SLODashboard()
        dash.record("http_get", 5.0)
        panel = dash.render_panel()
        assert "SLO DASHBOARD" in panel

    def test_slo_dashboard_render_panel_contains_operation(self) -> None:
        """render_panel() must include the operation name in the table."""
        dash = SLODashboard()
        dash.record("my_operation", 99.0)
        panel = dash.render_panel()
        assert "my_operation" in panel

    def test_get_slo_dashboard_singleton(self) -> None:
        """get_slo_dashboard() must return the same object on repeated calls."""
        d1 = get_slo_dashboard()
        d2 = get_slo_dashboard()
        assert d1 is d2

    def test_slo_dashboard_get_window_none_for_unknown(self) -> None:
        """get_window() must return None for an operation that hasn't been recorded."""
        dash = SLODashboard()
        assert dash.get_window("nonexistent_op") is None
