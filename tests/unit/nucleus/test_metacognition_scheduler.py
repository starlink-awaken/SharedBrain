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
# Test Metacognition Scheduler ≡ Test
# 内涵 ≝ {Test, Metacognition, Scheduler}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestMetacognitionScheduler)}
# 功能 ⊢ {Test_Metacognition, Metacognition_Scheduler, Scheduler_Init}
# =============================================================================

"""
tests/unit/nucleus/test_metacognition_scheduler.py

≥10 tests for MetacognitionScheduler — P13 Rule-S implementation.

Covers:
  - Instantiation (enabled / disabled)
  - manual trigger_reflection()
  - ReflectionReport structure and required keys
  - Insight keys: slo_health, audit_signal, system_maturity, reflection_cadence
  - Insight storage in SQLite (list_stored_insights)
  - Reflection with real SLORecorder data
  - Reflection with real AuditQueryEngine data
  - disable/enable lifecycle (stop / start)
  - Callback registration
  - Reflection count tracking
  - Concurrent manual triggers (thread-safety)
"""


import json

# ---------------------------------------------------------------------------
# Import under test
# ---------------------------------------------------------------------------
import threading
from pathlib import Path
from unittest.mock import MagicMock

import pytest

from nucleus.Z_Microkernel.organs.metacognition_scheduler import (
    DEFAULT_INTERVAL_SECONDS,
    MetacognitionScheduler,
    ReflectionReport,
    SystemStats,
)
from organs.D_Governance.organs.audit_query import AuditQueryEngine
from organs.D_Monitoring.organs.slo_recorder import SLORecorder

# ---------------------------------------------------------------------------
# Helpers / fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def scheduler(tmp_path):
    """Disabled scheduler (no background thread) backed by a temp DB."""
    db = str(tmp_path / "insights_test.db")
    s = MetacognitionScheduler(
        interval_s=3600,
        db_path=db,
        enabled=False,
    )
    yield s
    s.stop()


@pytest.fixture
def audit_engine(tmp_path):
    return AuditQueryEngine(db_path=str(tmp_path / "audit_test.db"))


@pytest.fixture
def slo_recorder(tmp_path):
    # Provide a mock dashboard so we don't need the real singleton
    from organs.D_Monitoring.slo_dashboard import SLODashboard

    mock_dash = MagicMock(spec=SLODashboard)
    return SLORecorder(
        db_path=str(tmp_path / "slo_test.db"),
        dashboard=mock_dash,
    )


# ---------------------------------------------------------------------------
# 1. Instantiation
# ---------------------------------------------------------------------------


def test_instantiation_disabled(tmp_path):
    """Scheduler can be created with enabled=False (no background thread)."""
    db = str(tmp_path / "ins.db")
    s = MetacognitionScheduler(db_path=db, enabled=False)
    assert not s.enabled
    assert s.get_reflection_count() == 0
    s.stop()


def test_instantiation_default_interval(tmp_path):
    """Default interval is 3600 seconds."""
    db = str(tmp_path / "ins.db")
    s = MetacognitionScheduler(db_path=db, enabled=False)
    assert s.interval_s == DEFAULT_INTERVAL_SECONDS
    s.stop()


def test_instantiation_custom_interval(tmp_path):
    """Custom interval is stored correctly."""
    db = str(tmp_path / "ins.db")
    s = MetacognitionScheduler(interval_s=120, db_path=db, enabled=False)
    assert s.interval_s == 120
    s.stop()


def test_db_file_created(tmp_path):
    """SQLite insights DB is created on instantiation."""
    db = str(tmp_path / "insights.db")
    MetacognitionScheduler(db_path=db, enabled=False).stop()
    assert Path(db).exists()


# ---------------------------------------------------------------------------
# 2. Manual trigger_reflection()
# ---------------------------------------------------------------------------


def test_trigger_returns_reflection_report(scheduler):
    report = scheduler.trigger_reflection()
    assert isinstance(report, ReflectionReport)


def test_trigger_report_has_id(scheduler):
    report = scheduler.trigger_reflection()
    assert report.report_id and len(report.report_id) == 36  # UUID4


def test_trigger_report_has_cycle_at(scheduler):
    report = scheduler.trigger_reflection()
    assert report.cycle_at and "T" in report.cycle_at  # ISO-8601


def test_trigger_increments_count(scheduler):
    assert scheduler.get_reflection_count() == 0
    scheduler.trigger_reflection()
    assert scheduler.get_reflection_count() == 1
    scheduler.trigger_reflection()
    assert scheduler.get_reflection_count() == 2


def test_trigger_updates_last_report(scheduler):
    assert scheduler.get_last_report() is None
    r1 = scheduler.trigger_reflection()
    assert scheduler.get_last_report() is r1
    r2 = scheduler.trigger_reflection()
    assert scheduler.get_last_report() is r2


# ---------------------------------------------------------------------------
# 3. ReflectionReport structure
# ---------------------------------------------------------------------------


def test_report_to_dict_has_required_keys(scheduler):
    report = scheduler.trigger_reflection()
    d = report.to_dict()
    for key in ("report_id", "cycle_at", "interval_s", "stats", "insights"):
        assert key in d, f"Missing key: {key}"


def test_report_stats_is_system_stats(scheduler):
    report = scheduler.trigger_reflection()
    assert isinstance(report.stats, SystemStats)


def test_report_insights_is_dict(scheduler):
    report = scheduler.trigger_reflection()
    assert isinstance(report.insights, dict)


# ---------------------------------------------------------------------------
# 4. Insight keys
# ---------------------------------------------------------------------------


def test_insights_contain_slo_health_key(scheduler):
    report = scheduler.trigger_reflection()
    assert "slo_health" in report.insights


def test_insights_contain_audit_signal_key(scheduler):
    report = scheduler.trigger_reflection()
    assert "audit_signal" in report.insights


def test_insights_contain_system_maturity_key(scheduler):
    report = scheduler.trigger_reflection()
    assert "system_maturity" in report.insights


def test_insights_contain_reflection_cadence_key(scheduler):
    report = scheduler.trigger_reflection()
    assert "reflection_cadence" in report.insights


def test_slo_health_insight_has_status_field(scheduler):
    report = scheduler.trigger_reflection()
    assert "status" in report.insights["slo_health"]


def test_audit_signal_has_signal_quality(scheduler):
    report = scheduler.trigger_reflection()
    assert "signal_quality" in report.insights["audit_signal"]


def test_system_maturity_has_score(scheduler):
    report = scheduler.trigger_reflection()
    assert "score" in report.insights["system_maturity"]


def test_system_maturity_score_in_range(scheduler):
    report = scheduler.trigger_reflection()
    score = report.insights["system_maturity"]["score"]
    assert 0.0 <= score <= 1.0


def test_reflection_cadence_has_interval(scheduler):
    report = scheduler.trigger_reflection()
    assert report.insights["reflection_cadence"]["interval_s"] == 3600


# ---------------------------------------------------------------------------
# 5. Insight storage in SQLite
# ---------------------------------------------------------------------------


def test_trigger_persists_to_db(scheduler):
    scheduler.trigger_reflection()
    stored = scheduler.list_stored_insights()
    assert len(stored) == 1


def test_multiple_triggers_persist_multiple_rows(scheduler):
    scheduler.trigger_reflection()
    scheduler.trigger_reflection()
    scheduler.trigger_reflection()
    stored = scheduler.list_stored_insights()
    assert len(stored) == 3


def test_stored_insight_has_expected_columns(scheduler):
    scheduler.trigger_reflection()
    row = scheduler.list_stored_insights()[0]
    for col in ("id", "cycle_at", "interval_s", "stats", "insights", "raw_report"):
        assert col in row, f"Missing column: {col}"


def test_stored_insights_json_parseable(scheduler):
    scheduler.trigger_reflection()
    row = scheduler.list_stored_insights()[0]
    parsed_insights = json.loads(row["insights"])
    assert "slo_health" in parsed_insights


def test_list_stored_insights_respects_limit(scheduler):
    for _ in range(5):
        scheduler.trigger_reflection()
    assert len(scheduler.list_stored_insights(limit=2)) == 2


# ---------------------------------------------------------------------------
# 6. Real SLORecorder integration
# ---------------------------------------------------------------------------


def test_reflection_with_real_slo_data(tmp_path, slo_recorder):
    """Reflection correctly counts SLO endpoints from a real SLORecorder."""
    # Seed SLO data — 2 endpoints, 1 fast (passes), 1 slow (fails p95)
    slo_recorder.record("/api/fast", 50.0, True)
    slo_recorder.record("/api/fast", 60.0, True)
    slo_recorder.record("/api/slow", 800.0, True)
    slo_recorder.record("/api/slow", 900.0, True)

    db = str(tmp_path / "mc_slo.db")
    s = MetacognitionScheduler(db_path=db, slo_recorder=slo_recorder, enabled=False)
    report = s.trigger_reflection()
    s.stop()

    assert report.stats.slo_endpoints == 2
    insight = report.insights["slo_health"]
    assert insight["endpoints_total"] == 2


def test_slo_health_status_healthy_when_all_pass(tmp_path, slo_recorder):
    """When all SLO endpoints pass, health status is 'healthy'."""
    slo_recorder.record("/api/ok", 100.0, True)
    slo_recorder.record("/api/ok", 120.0, True)

    db = str(tmp_path / "mc_h.db")
    s = MetacognitionScheduler(db_path=db, slo_recorder=slo_recorder, enabled=False)
    report = s.trigger_reflection()
    s.stop()

    # Only one endpoint seeded — it should pass (100ms p95 < 500ms threshold)
    insight = report.insights["slo_health"]
    assert insight["status"] == "healthy"


# ---------------------------------------------------------------------------
# 7. Real AuditQueryEngine integration
# ---------------------------------------------------------------------------


def test_reflection_with_real_audit_data(tmp_path, audit_engine):
    """Reflection counts audit events from a real AuditQueryEngine."""
    audit_engine.record("test_event", "nucleus", "scheduler", {})
    audit_engine.record("test_event", "nucleus", "scheduler", {})

    db = str(tmp_path / "mc_audit.db")
    s = MetacognitionScheduler(db_path=db, audit_engine=audit_engine, enabled=False)
    report = s.trigger_reflection()
    s.stop()

    # At least 2 events recorded
    assert report.stats.audit_event_count >= 2


def test_audit_signal_error_ratio_with_errors(tmp_path, audit_engine):
    """Error ratio is computed correctly when ERROR events are present."""
    audit_engine.record("ok_event", "nucleus", "tester", {}, severity="INFO")
    audit_engine.record("ok_event", "nucleus", "tester", {}, severity="INFO")
    audit_engine.record("bad_event", "nucleus", "tester", {}, severity="ERROR")

    db = str(tmp_path / "mc_err.db")
    s = MetacognitionScheduler(db_path=db, audit_engine=audit_engine, enabled=False)
    report = s.trigger_reflection()
    s.stop()

    signal = report.insights["audit_signal"]
    assert signal["error_count"] >= 1
    assert signal["error_ratio"] > 0


# ---------------------------------------------------------------------------
# 8. Disable / enable lifecycle
# ---------------------------------------------------------------------------


def test_disabled_scheduler_has_no_background_thread(tmp_path):
    db = str(tmp_path / "ins.db")
    s = MetacognitionScheduler(db_path=db, enabled=False)
    assert not s.enabled
    # _thread is None or not alive
    assert s._thread is None or not s._thread.is_alive()
    s.stop()


def test_stop_is_idempotent(scheduler):
    """Calling stop() multiple times does not raise."""
    scheduler.stop()
    scheduler.stop()


# ---------------------------------------------------------------------------
# 9. Callback registration
# ---------------------------------------------------------------------------


def test_callback_called_on_reflection(scheduler):
    received: list[ReflectionReport] = []
    scheduler.register_callback(received.append)
    scheduler.trigger_reflection()
    assert len(received) == 1
    assert isinstance(received[0], ReflectionReport)


def test_multiple_callbacks_all_called(scheduler):
    calls: list[int] = []
    scheduler.register_callback(lambda r: calls.append(1))
    scheduler.register_callback(lambda r: calls.append(2))
    scheduler.trigger_reflection()
    assert calls == [1, 2]


# ---------------------------------------------------------------------------
# 10. Thread safety (concurrent triggers)
# ---------------------------------------------------------------------------


def test_concurrent_triggers_are_thread_safe(tmp_path):
    """Multiple threads triggering reflection simultaneously must not raise."""
    db = str(tmp_path / "conc.db")
    s = MetacognitionScheduler(db_path=db, enabled=False)

    errors: list[Exception] = []

    def _reflect():
        try:
            s.trigger_reflection()
        except Exception as exc:  # noqa: BLE001
            errors.append(exc)

    threads = [threading.Thread(target=_reflect) for _ in range(5)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    s.stop()
    assert errors == [], f"Unexpected errors: {errors}"
    assert s.get_reflection_count() == 5
