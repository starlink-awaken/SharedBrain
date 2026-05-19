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
# Test M10 Slo Recorder ≡ Test
# 内涵 ≝ {Test, M10, Slo, Recorder}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestM10SloRecorder)}
# 功能 ⊢ {Test_M10, M10_Slo, Slo_Init}
# =============================================================================

"""
Unit tests for SLORecorder — WS-MON Phase 10A P0.

Tests cover:
- record() persists to SQLite
- SLO threshold evaluation (p95 < 500ms, availability > 99%)
- get_slo_status() returns correct SLOStatus per endpoint
- Fixes TD-015: SLO recording was never called
"""


import sqlite3
import time
from pathlib import Path

import pytest


@pytest.fixture()
def tmp_db(tmp_path: Path):
    return tmp_path / "slo.db"


@pytest.fixture()
def recorder(tmp_db: Path):
    from organs.D_Monitoring.organs.slo_recorder import SLORecorder

    return SLORecorder(db_path=str(tmp_db))


# ---------------------------------------------------------------------------
# SLOStatus dataclass
# ---------------------------------------------------------------------------


class TestSLOStatusDataclass:
    def test_fields_exist(self):
        from organs.D_Monitoring.organs.slo_recorder import SLOStatus

        s = SLOStatus(
            endpoint="/health",
            p95_ms=120.0,
            availability=0.999,
            sample_count=200,
            p95_ok=True,
            availability_ok=True,
            slo_ok=True,
        )
        assert s.endpoint == "/health"
        assert s.slo_ok is True

    def test_slo_ok_false_when_p95_breach(self):
        from organs.D_Monitoring.organs.slo_recorder import SLOStatus

        s = SLOStatus(
            endpoint="/slow",
            p95_ms=600.0,
            availability=0.999,
            sample_count=100,
            p95_ok=False,
            availability_ok=True,
            slo_ok=False,
        )
        assert s.slo_ok is False
        assert s.p95_ok is False


# ---------------------------------------------------------------------------
# record()
# ---------------------------------------------------------------------------


class TestRecord:
    def test_record_persists_success(self, recorder, tmp_db):
        recorder.record("/api/v1/search", 120.0, success=True)
        conn = sqlite3.connect(str(tmp_db))
        rows = conn.execute("SELECT endpoint, latency_ms, success FROM slo_records").fetchall()
        conn.close()
        assert len(rows) == 1
        assert rows[0][0] == "/api/v1/search"
        assert rows[0][1] == 120.0
        assert rows[0][2] == 1

    def test_record_persists_failure(self, recorder, tmp_db):
        recorder.record("/api/v1/fail", 50.0, success=False)
        conn = sqlite3.connect(str(tmp_db))
        rows = conn.execute("SELECT success FROM slo_records").fetchall()
        conn.close()
        assert rows[0][0] == 0

    def test_record_multiple_calls(self, recorder, tmp_db):
        for i in range(5):
            recorder.record("/ep", float(i * 10), success=True)
        conn = sqlite3.connect(str(tmp_db))
        count = conn.execute("SELECT COUNT(*) FROM slo_records").fetchone()[0]
        conn.close()
        assert count == 5

    def test_record_also_calls_slo_dashboard(self, recorder):
        """SLODashboard.record() must be called (TD-015 fix)."""
        recorder.record("/health", 50.0, success=True)
        dashboard = recorder._dashboard
        window = dashboard.get_window("/health")
        assert window is not None
        assert window.count >= 1

    def test_db_created_automatically(self, tmp_path):
        from organs.D_Monitoring.organs.slo_recorder import SLORecorder

        nested = tmp_path / "x" / "y" / "slo.db"
        SLORecorder(db_path=str(nested))
        assert nested.exists()


# ---------------------------------------------------------------------------
# get_slo_status()
# ---------------------------------------------------------------------------


class TestGetSloStatus:
    def _insert_records(
        self, db_path: str, endpoint: str, latencies: list[float], successes: list[bool]
    ):
        now = time.time()
        conn = sqlite3.connect(db_path)
        for lat, ok in zip(latencies, successes, strict=False):
            conn.execute(
                "INSERT INTO slo_records (endpoint, latency_ms, success, recorded_at) VALUES (?,?,?,?)",
                (endpoint, lat, 1 if ok else 0, now),
            )
        conn.commit()
        conn.close()

    def test_status_healthy(self, recorder, tmp_db):
        """p95 < 500ms and availability > 99% → slo_ok=True."""
        latencies = [50.0] * 100  # all 50ms
        successes = [True] * 100
        self._insert_records(str(tmp_db), "/fast", latencies, successes)
        statuses = recorder.get_slo_status()
        assert "/fast" in statuses
        s = statuses["/fast"]
        assert s.p95_ok is True
        assert s.availability_ok is True
        assert s.slo_ok is True

    def test_status_p95_breach(self, recorder, tmp_db):
        """p95 >= 500ms → p95_ok=False, slo_ok=False."""
        latencies = [100.0] * 94 + [600.0] * 6  # p95 will be ≥500
        successes = [True] * 100
        self._insert_records(str(tmp_db), "/slow", latencies, successes)
        statuses = recorder.get_slo_status()
        assert "/slow" in statuses
        s = statuses["/slow"]
        assert s.p95_ok is False
        assert s.slo_ok is False

    def test_status_availability_breach(self, recorder, tmp_db):
        """Availability < 99% → availability_ok=False, slo_ok=False."""
        latencies = [10.0] * 100
        successes = [True] * 90 + [False] * 10  # 90% availability
        self._insert_records(str(tmp_db), "/flaky", latencies, successes)
        statuses = recorder.get_slo_status()
        assert "/flaky" in statuses
        s = statuses["/flaky"]
        assert s.availability_ok is False
        assert s.slo_ok is False

    def test_empty_returns_empty_dict(self, recorder):
        statuses = recorder.get_slo_status()
        assert isinstance(statuses, dict)
        # No records, no status entries
        assert len(statuses) == 0

    def test_multiple_endpoints_tracked_separately(self, recorder, tmp_db):
        self._insert_records(str(tmp_db), "/a", [10.0] * 10, [True] * 10)
        self._insert_records(str(tmp_db), "/b", [800.0] * 10, [True] * 10)
        statuses = recorder.get_slo_status()
        assert statuses["/a"].slo_ok is True
        assert statuses["/b"].slo_ok is False

    def test_custom_thresholds(self, tmp_path):
        """Custom thresholds are respected."""
        from organs.D_Monitoring.organs.slo_recorder import SLORecorder

        rec = SLORecorder(
            db_path=str(tmp_path / "slo.db"),
            p95_threshold_ms=200.0,  # tighter threshold
            availability_threshold=0.95,
        )
        # Insert 100 records: 50 at 50ms and 50 at 400ms.
        # p95 (index 94 of 100 sorted) will be 400ms > 200ms threshold.
        now = time.time()
        conn = sqlite3.connect(str(tmp_path / "slo.db"))
        for i in range(100):
            conn.execute(
                "INSERT INTO slo_records (endpoint, latency_ms, success, recorded_at) VALUES (?,?,?,?)",
                ("/custom", 400.0 if i >= 50 else 50.0, 1, now),
            )
        conn.commit()
        conn.close()
        statuses = rec.get_slo_status()
        assert statuses["/custom"].p95_ok is False
