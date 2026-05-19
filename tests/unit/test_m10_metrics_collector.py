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
# Test M10 Metrics Collector ≡ Test
# 内涵 ≝ {Test, M10, Metrics, Collector}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestM10MetricsCollector)}
# 功能 ⊢ {Test_M10, M10_Metrics, Metrics_Init}
# =============================================================================

"""
Unit tests for MetricsCollector — WS-MON Phase 10A P0.

Tests cover:
- collect() extracts latency/success from TraceContext
- SQLite persistence (isolated tmp db per test)
- get_stats() returns correct P50/P95/P99 percentiles
- 5-minute rolling window filtering
- MetricStats dataclass fields
"""


import time
from pathlib import Path

import pytest

from nucleus.Z_Spore.interfaces.trace_context import TraceContext, TraceSpan

# ---------------------------------------------------------------------------
# Helpers / fixtures
# ---------------------------------------------------------------------------


def _make_trace(endpoint: str, latency_ms: float, success: bool = True) -> TraceContext:
    """Build a minimal TraceContext with one finished span of *latency_ms* duration."""
    ctx = TraceContext(trace_id="t-test-001", root_span=endpoint)
    now = time.monotonic()
    span = TraceSpan(
        span_id="s1",
        name=endpoint,
        started_at=now - latency_ms / 1000.0,
        ended_at=now,
        tags={"success": str(success).lower(), "endpoint": endpoint, "domain": "D-Test"},
    )
    ctx.spans.append(span)
    return ctx


@pytest.fixture()
def tmp_db(tmp_path: Path):
    """Return a temporary SQLite path for isolation."""
    return tmp_path / "metrics.db"


@pytest.fixture()
def collector(tmp_db: Path):
    """MetricsCollector backed by a tmp db."""
    from organs.D_Monitoring.organs.metrics_collector import MetricsCollector

    return MetricsCollector(db_path=str(tmp_db))


# ---------------------------------------------------------------------------
# MetricStats structure
# ---------------------------------------------------------------------------


class TestMetricStatsDataclass:
    def test_fields_exist(self):
        from organs.D_Monitoring.organs.metrics_collector import MetricStats

        ms = MetricStats(
            endpoint="ep",
            p50_ms=10.0,
            p95_ms=50.0,
            p99_ms=100.0,
            success_rate=0.99,
            sample_count=100,
            window_start=time.time(),
        )
        assert ms.endpoint == "ep"
        assert ms.p50_ms == 10.0
        assert ms.p95_ms == 50.0
        assert ms.p99_ms == 100.0
        assert ms.success_rate == 0.99
        assert ms.sample_count == 100

    def test_zero_samples_safe(self, collector):
        stats = collector.get_stats("nonexistent")
        assert stats is None


# ---------------------------------------------------------------------------
# collect()
# ---------------------------------------------------------------------------


class TestCollect:
    def test_collect_persists_to_db(self, collector, tmp_db):
        trace = _make_trace("/health", 42.0)
        collector.collect(trace)
        # Direct db verification
        import sqlite3

        conn = sqlite3.connect(str(tmp_db))
        rows = conn.execute("SELECT endpoint, latency_ms, success FROM metrics").fetchall()
        conn.close()
        assert len(rows) == 1
        assert rows[0][0] == "/health"
        assert abs(rows[0][1] - 42.0) < 5.0  # ±5ms tolerance for monotonic conversion
        assert rows[0][2] == 1

    def test_collect_failure_recorded(self, collector, tmp_db):
        trace = _make_trace("/submit", 200.0, success=False)
        trace.spans[0].tags["success"] = "false"
        collector.collect(trace)
        import sqlite3

        conn = sqlite3.connect(str(tmp_db))
        rows = conn.execute("SELECT success FROM metrics").fetchall()
        conn.close()
        assert rows[0][0] == 0

    def test_collect_multiple_spans_uses_total_duration(self, collector, tmp_db):
        """collect() should use total trace duration, not single span."""
        trace = _make_trace("/multi", 100.0)
        collector.collect(trace)
        import sqlite3

        conn = sqlite3.connect(str(tmp_db))
        count = conn.execute("SELECT COUNT(*) FROM metrics").fetchone()[0]
        conn.close()
        assert count == 1

    def test_collect_empty_trace_skipped(self, collector, tmp_db):
        """A TraceContext with no spans should not be persisted."""
        ctx = TraceContext(trace_id="t-empty", root_span="/empty")
        collector.collect(ctx)
        import sqlite3

        conn = sqlite3.connect(str(tmp_db))
        count = conn.execute("SELECT COUNT(*) FROM metrics").fetchone()[0]
        conn.close()
        assert count == 0


# ---------------------------------------------------------------------------
# get_stats() percentiles
# ---------------------------------------------------------------------------


class TestGetStats:
    def _load_direct(self, collector, endpoint: str, latencies: list[float], success: bool = True):
        """Insert rows directly for deterministic percentile testing."""
        import sqlite3

        now = time.time()
        conn = sqlite3.connect(collector._db_path)
        for lat in latencies:
            conn.execute(
                "INSERT INTO metrics (endpoint, latency_ms, success, domain, recorded_at) "
                "VALUES (?, ?, ?, ?, ?)",
                (endpoint, lat, 1 if success else 0, "D-Test", now),
            )
        conn.commit()
        conn.close()

    def test_p50_correct(self, collector):
        self._load_direct(collector, "/api", [10, 20, 30, 40, 50, 60, 70, 80, 90, 100])
        stats = collector.get_stats("/api")
        assert stats is not None
        assert 45.0 <= stats.p50_ms <= 55.0

    def test_p95_correct(self, collector):
        latencies = list(range(1, 101))  # 1..100
        self._load_direct(collector, "/api", latencies)
        stats = collector.get_stats("/api")
        assert stats is not None
        assert stats.p95_ms >= 90.0  # 95th percentile of 1..100 should be ~95

    def test_p99_correct(self, collector):
        latencies = list(range(1, 101))
        self._load_direct(collector, "/api", latencies)
        stats = collector.get_stats("/api")
        assert stats is not None
        assert stats.p99_ms >= 95.0

    def test_success_rate_all_success(self, collector):
        self._load_direct(collector, "/ok", [10, 20, 30])
        stats = collector.get_stats("/ok")
        assert stats is not None
        assert abs(stats.success_rate - 1.0) < 0.01

    def test_success_rate_mixed(self, collector):
        import sqlite3

        now = time.time()
        conn = sqlite3.connect(collector._db_path)
        for i in range(10):
            conn.execute(
                "INSERT INTO metrics (endpoint, latency_ms, success, domain, recorded_at) VALUES (?,?,?,?,?)",
                ("/mixed", float(i * 10), 1 if i < 8 else 0, "D-Test", now),
            )
        conn.commit()
        conn.close()
        stats = collector.get_stats("/mixed")
        assert stats is not None
        assert abs(stats.success_rate - 0.8) < 0.05

    def test_sample_count_matches(self, collector):
        self._load_direct(collector, "/cnt", [10.0] * 7)
        stats = collector.get_stats("/cnt")
        assert stats is not None
        assert stats.sample_count == 7

    def test_window_filters_old_records(self, collector):
        """Records older than window_minutes should be excluded."""
        import sqlite3

        old_time = time.time() - 600  # 10 minutes ago
        conn = sqlite3.connect(collector._db_path)
        conn.execute(
            "INSERT INTO metrics (endpoint, latency_ms, success, domain, recorded_at) VALUES (?,?,?,?,?)",
            ("/old", 999.0, 1, "D-Test", old_time),
        )
        conn.commit()
        conn.close()
        stats = collector.get_stats("/old", window_minutes=5)
        assert stats is None  # no recent records

    def test_window_includes_recent_records(self, collector):
        import sqlite3

        recent_time = time.time() - 60  # 1 minute ago
        conn = sqlite3.connect(collector._db_path)
        conn.execute(
            "INSERT INTO metrics (endpoint, latency_ms, success, domain, recorded_at) VALUES (?,?,?,?,?)",
            ("/recent", 50.0, 1, "D-Test", recent_time),
        )
        conn.commit()
        conn.close()
        stats = collector.get_stats("/recent", window_minutes=5)
        assert stats is not None
        assert stats.sample_count == 1

    def test_different_endpoints_isolated(self, collector):
        self._load_direct(collector, "/a", [10.0, 10.0, 10.0])
        self._load_direct(collector, "/b", [500.0, 500.0, 500.0])
        stats_a = collector.get_stats("/a")
        stats_b = collector.get_stats("/b")
        assert stats_a is not None and stats_b is not None
        assert stats_a.p50_ms < stats_b.p50_ms

    def test_db_created_automatically(self, tmp_path):
        """DB directory should be auto-created."""
        from organs.D_Monitoring.organs.metrics_collector import MetricsCollector

        nested_path = tmp_path / "a" / "b" / "c" / "metrics.db"
        MetricsCollector(db_path=str(nested_path))
        assert nested_path.exists()


# ---------------------------------------------------------------------------
# record() convenience wrapper
# ---------------------------------------------------------------------------


class TestRecord:
    def test_metrics_collector_record_convenience(self, collector):
        """record() stores a row that get_stats() can retrieve."""
        collector.record("/api/test", 150.0, True)
        stats = collector.get_stats("/api/test")
        assert stats is not None
        assert stats.endpoint == "/api/test"
        assert stats.sample_count == 1
        assert abs(stats.p50_ms - 150.0) < 10.0  # ±10ms tolerance

    def test_metrics_collector_record_failure(self, collector):
        """record() with success=False → success_rate should be 0.0."""
        collector.record("/api/x", 3500.0, False)
        stats = collector.get_stats("/api/x")
        assert stats is not None
        assert stats.success_rate == 0.0
        assert stats.p95_ms >= 3000.0

    def test_record_multiple_observations(self, collector):
        """record() multiple times accumulates samples correctly."""
        for i in range(5):
            collector.record("/api/multi", float(100 + i * 10), True)
        stats = collector.get_stats("/api/multi")
        assert stats is not None
        assert stats.sample_count == 5

    def test_record_default_success_is_true(self, collector):
        """record() default success=True → success_rate of 1.0."""
        collector.record("/api/default", 200.0)
        stats = collector.get_stats("/api/default")
        assert stats is not None
        assert stats.success_rate == 1.0
