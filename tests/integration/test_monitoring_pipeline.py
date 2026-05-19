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
# Test Monitoring Pipeline ≡ Test
# 内涵 ≝ {Test, Monitoring, Pipeline}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestMonitoringPipeline)}
# 功能 ⊢ {Test_Monitoring, Monitoring_Pipeline, Pipeline_Init}
# =============================================================================

"""
Integration tests for the D-Monitoring pipeline — WS-MON Phase 10A P0.

End-to-end flow: TraceIntegrator → MetricsCollector → SLORecorder → AlertRouter.

Tests run against real SQLite (tmp dir) to validate the full pipeline.
"""


import sqlite3
import time
from pathlib import Path

import pytest


@pytest.fixture()
def pipeline(tmp_path: Path):
    """Return an initialized TraceIntegrator with tmp DBs for full pipeline testing."""
    from organs.D_Monitoring.organs.trace_integrator import TraceIntegrator

    return TraceIntegrator(
        metrics_db=str(tmp_path / "metrics.db"),
        slo_db=str(tmp_path / "slo.db"),
        alerts_db=str(tmp_path / "alerts.db"),
    )


@pytest.fixture()
def tmp_dbs(tmp_path: Path):
    return {
        "metrics": tmp_path / "metrics.db",
        "slo": tmp_path / "slo.db",
        "alerts": tmp_path / "alerts.db",
        "root": tmp_path,
    }


# ---------------------------------------------------------------------------
# Full pipeline: collect → record → alert
# ---------------------------------------------------------------------------


class TestMonitoringPipeline:
    def test_happy_path_request_tracked(self, pipeline, tmp_path):
        """A normal fast request is tracked through the full pipeline."""
        trace = pipeline.on_request_start("trace-001", "/health")
        time.sleep(0.005)
        pipeline.on_request_end(trace, success=True)

        # Verify metrics persisted
        conn = sqlite3.connect(str(tmp_path / "metrics.db"))
        metrics_count = conn.execute("SELECT COUNT(*) FROM metrics").fetchone()[0]
        conn.close()
        assert metrics_count == 1

        # Verify SLO recorded
        conn = sqlite3.connect(str(tmp_path / "slo.db"))
        slo_count = conn.execute("SELECT COUNT(*) FROM slo_records").fetchone()[0]
        conn.close()
        assert slo_count == 1

    def test_error_request_tracked(self, pipeline, tmp_path):
        """Failed requests are tracked with success=False."""
        trace = pipeline.on_request_start("trace-002", "/submit")
        pipeline.on_request_end(trace, success=False, error="ValidationError: bad input")

        conn = sqlite3.connect(str(tmp_path / "metrics.db"))
        rows = conn.execute("SELECT success FROM metrics").fetchall()
        conn.close()
        assert rows[0][0] == 0

        conn = sqlite3.connect(str(tmp_path / "slo.db"))
        rows = conn.execute("SELECT success FROM slo_records").fetchall()
        conn.close()
        assert rows[0][0] == 0

    def test_slo_status_reflects_pipeline_data(self, pipeline, tmp_path):
        """get_slo_status() integrates pipeline data correctly."""
        # Generate 100 fast successful requests
        for i in range(100):
            trace = pipeline.on_request_start(f"t-{i}", "/fast")
            pipeline.on_request_end(trace, success=True)

        status = pipeline.slo_recorder.get_slo_status()
        assert "/fast" in status
        s = status["/fast"]
        assert s.sample_count == 100
        assert s.p95_ok is True  # fast requests, well under 500ms
        assert s.availability_ok is True

    def test_slow_requests_breach_slo(self, pipeline, tmp_path):
        """Slow requests (>500ms p95) breach SLO and trigger alerts."""

        # Insert slow data directly to bypass real-time constraint
        now = time.time()
        conn = sqlite3.connect(str(tmp_path / "slo.db"))
        for _ in range(100):
            conn.execute(
                "INSERT INTO slo_records (endpoint, latency_ms, success, recorded_at) VALUES (?,?,?,?)",
                ("/slow_ep", 800.0, 1, now),
            )
        conn.commit()
        conn.close()

        status = pipeline.slo_recorder.get_slo_status()
        assert "/slow_ep" in status
        assert status["/slow_ep"].p95_ok is False
        assert status["/slow_ep"].slo_ok is False

    def test_alert_router_evaluate_end_to_end(self, pipeline, tmp_path):
        """AlertRouter.evaluate() produces alerts for breached SLO."""
        from organs.D_Monitoring.organs.alert_router import AlertLevel
        from organs.D_Monitoring.organs.metrics_collector import MetricStats
        from organs.D_Monitoring.organs.slo_recorder import SLOStatus

        stats = MetricStats(
            endpoint="/critical_ep",
            p50_ms=200.0,
            p95_ms=1200.0,  # way over 500ms threshold
            p99_ms=2000.0,
            success_rate=0.50,  # 50% error rate
            sample_count=100,
            window_start=time.time() - 300,
        )
        slo_status = SLOStatus(
            endpoint="/critical_ep",
            p95_ms=1200.0,
            availability=0.50,
            sample_count=100,
            p95_ok=False,
            availability_ok=False,
            slo_ok=False,
        )

        alerts = pipeline.alert_router.evaluate(stats, slo_status)
        assert len(alerts) > 0
        assert any(a.level >= AlertLevel.CRITICAL for a in alerts)

    def test_metrics_p95_computation_end_to_end(self, pipeline, tmp_path):
        """MetricsCollector.get_stats() returns correct P95 from pipeline data."""
        now = time.time()
        conn = sqlite3.connect(str(tmp_path / "metrics.db"))
        for i in range(100):
            conn.execute(
                "INSERT INTO metrics (endpoint, latency_ms, success, domain, recorded_at) VALUES (?,?,?,?,?)",
                ("/measure", float(i + 1), 1, "D-Test", now),
            )
        conn.commit()
        conn.close()

        stats = pipeline.metrics_collector.get_stats("/measure")
        assert stats is not None
        assert stats.p95_ms >= 90.0
        assert stats.sample_count == 100

    def test_full_pipeline_concurrent_endpoints(self, pipeline, tmp_path):
        """Multiple endpoints tracked independently."""
        endpoints = ["/api/search", "/api/create", "/api/delete"]
        for ep in endpoints:
            for i in range(10):
                trace = pipeline.on_request_start(f"t-{ep}-{i}", ep)
                pipeline.on_request_end(trace, success=True)

        status = pipeline.slo_recorder.get_slo_status()
        for ep in endpoints:
            assert ep in status
            assert status[ep].sample_count == 10

    def test_pipeline_components_accessible(self, pipeline):
        """TraceIntegrator exposes its components for direct access."""
        from organs.D_Monitoring.organs.alert_router import AlertRouter
        from organs.D_Monitoring.organs.metrics_collector import MetricsCollector
        from organs.D_Monitoring.organs.slo_recorder import SLORecorder

        assert isinstance(pipeline.metrics_collector, MetricsCollector)
        assert isinstance(pipeline.slo_recorder, SLORecorder)
        assert isinstance(pipeline.alert_router, AlertRouter)
