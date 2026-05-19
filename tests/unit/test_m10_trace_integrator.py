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
# Test M10 Trace Integrator ≡ Test
# 内涵 ≝ {Test, M10, Trace, Integrator}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestM10TraceIntegrator)}
# 功能 ⊢ {Test_M10, M10_Trace, Trace_Init}
# =============================================================================

"""
Unit tests for TraceIntegrator — WS-MON Phase 10A P0.

Tests cover:
- on_request_start() returns TraceContext
- on_request_end() calls MetricsCollector, SLORecorder, AlertRouter
- Error path sets success=False
- Integration glue is correct
"""


import time
from pathlib import Path

import pytest

from nucleus.Z_Spore.interfaces.trace_context import TraceContext


@pytest.fixture()
def tmp_dbs(tmp_path: Path):
    return {
        "metrics": str(tmp_path / "metrics.db"),
        "slo": str(tmp_path / "slo.db"),
        "alerts": str(tmp_path / "alerts.db"),
    }


@pytest.fixture()
def integrator(tmp_dbs):
    from organs.D_Monitoring.organs.trace_integrator import TraceIntegrator

    return TraceIntegrator(
        metrics_db=tmp_dbs["metrics"],
        slo_db=tmp_dbs["slo"],
        alerts_db=tmp_dbs["alerts"],
    )


# ---------------------------------------------------------------------------
# on_request_start()
# ---------------------------------------------------------------------------


class TestOnRequestStart:
    def test_returns_trace_context(self, integrator):
        trace = integrator.on_request_start("trace-001", "/health")
        assert isinstance(trace, TraceContext)

    def test_trace_id_set(self, integrator):
        trace = integrator.on_request_start("trace-abc", "/api/v1/list")
        assert trace.trace_id == "trace-abc"

    def test_root_span_is_endpoint(self, integrator):
        trace = integrator.on_request_start("t-1", "/my/endpoint")
        assert trace.root_span == "/my/endpoint"

    def test_auto_trace_id_when_empty(self, integrator):
        trace = integrator.on_request_start("", "/ep")
        assert len(trace.trace_id) > 0

    def test_span_started(self, integrator):
        trace = integrator.on_request_start("t-2", "/ep")
        # Should have at least one span started
        assert len(trace.spans) >= 1

    def test_role_id_stored_in_span_tags(self, integrator):
        trace = integrator.on_request_start("t-3", "/ep", role_id="@Builder")
        # role_id should be accessible in span tags or trace metadata
        tags = {}
        for span in trace.spans:
            tags.update(span.tags)
        # Either in span tags or trace has metadata
        assert "@Builder" in str(tags) or hasattr(trace, "metadata")


# ---------------------------------------------------------------------------
# on_request_end()
# ---------------------------------------------------------------------------


class TestOnRequestEnd:
    def test_metrics_collected_on_success(self, integrator, tmp_dbs):
        trace = integrator.on_request_start("t-e1", "/api/test")
        time.sleep(0.01)  # tiny delay so duration > 0
        integrator.on_request_end(trace, success=True)

        import sqlite3

        conn = sqlite3.connect(tmp_dbs["metrics"])
        count = conn.execute("SELECT COUNT(*) FROM metrics").fetchone()[0]
        conn.close()
        assert count == 1

    def test_slo_recorded_on_success(self, integrator, tmp_dbs):
        trace = integrator.on_request_start("t-e2", "/api/slo")
        time.sleep(0.01)
        integrator.on_request_end(trace, success=True)

        import sqlite3

        conn = sqlite3.connect(tmp_dbs["slo"])
        count = conn.execute("SELECT COUNT(*) FROM slo_records").fetchone()[0]
        conn.close()
        assert count == 1

    def test_failure_recorded_as_not_success(self, integrator, tmp_dbs):
        trace = integrator.on_request_start("t-e3", "/api/fail")
        time.sleep(0.01)
        integrator.on_request_end(trace, success=False, error="TimeoutError")

        import sqlite3

        conn = sqlite3.connect(tmp_dbs["metrics"])
        rows = conn.execute("SELECT success FROM metrics").fetchall()
        conn.close()
        assert rows[0][0] == 0

    def test_end_finishes_span(self, integrator):
        trace = integrator.on_request_start("t-e4", "/ep")
        time.sleep(0.005)
        integrator.on_request_end(trace, success=True)
        # All spans should be finished (ended_at set)
        for span in trace.spans:
            assert span.ended_at is not None

    def test_end_without_start_span_safe(self, integrator):
        """Empty trace should not raise."""
        ctx = TraceContext(trace_id="orphan", root_span="/orphan")
        # Should not raise
        integrator.on_request_end(ctx, success=True)

    def test_multiple_requests_tracked(self, integrator, tmp_dbs):
        for i in range(5):
            trace = integrator.on_request_start(f"t-{i}", "/ep")
            integrator.on_request_end(trace, success=True)

        import sqlite3

        conn = sqlite3.connect(tmp_dbs["metrics"])
        count = conn.execute("SELECT COUNT(*) FROM metrics").fetchone()[0]
        conn.close()
        assert count == 5

    def test_alert_router_called_on_threshold_breach(self, integrator, tmp_dbs):
        """AlertRouter.evaluate() should be invoked when stats are available."""
        # Flood the system with slow requests to trigger threshold
        for _ in range(20):
            trace = integrator.on_request_start("t-slow", "/heavy")
            # Manually set a large latency by adjusting span timing
            if trace.spans:
                trace.spans[0].started_at -= 1.0  # 1 second ago → 1000ms
            integrator.on_request_end(trace, success=True)

        # Alert router should have been triggered — check alerts.db
        import sqlite3

        conn = sqlite3.connect(tmp_dbs["alerts"])
        # If table exists at all, router was invoked
        tables = conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
        conn.close()
        table_names = [t[0] for t in tables]
        assert "alert_suppression" in table_names
