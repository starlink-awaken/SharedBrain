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
# Test M10b Audit Query ≡ Test
# 内涵 ≝ {Test, M10b, Audit, Query}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestM10bAuditQuery)}
# 功能 ⊢ {Test_M10b, M10b_Audit, Audit_Init}
# =============================================================================

"""
tests/unit/test_m10b_audit_query.py

≥20 tests for AuditQueryEngine — Phase 10B Workstream DATA (M10B-3).
"""


import time
from datetime import UTC, datetime

import pytest

from organs.D_Governance.organs.audit_query import (
    SEVERITY_ERROR,
    SEVERITY_INFO,
    SEVERITY_WARN,
    AuditEvent,
    AuditQueryEngine,
)

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def engine(tmp_path):
    """AuditQueryEngine backed by a temp SQLite file."""
    db = str(tmp_path / "audit_test.db")
    return AuditQueryEngine(db_path=db)


# ---------------------------------------------------------------------------
# record() tests
# ---------------------------------------------------------------------------


def test_record_returns_audit_event(engine):
    event = engine.record("adr_created", "governance", "tester", {"adr_id": "X"})
    assert isinstance(event, AuditEvent)


def test_record_event_has_id(engine):
    event = engine.record("gate_review", "monitoring", "ci", {})
    assert event.id and len(event.id) == 36  # UUID4


def test_record_correct_event_type(engine):
    event = engine.record("phase_transition", "economy", "scheduler", {})
    assert event.event_type == "phase_transition"


def test_record_correct_domain(engine):
    event = engine.record("error_occurred", "immunity", "watchdog", {"code": 500})
    assert event.domain == "immunity"


def test_record_correct_actor(engine):
    event = engine.record("adr_created", "governance", "prime", {})
    assert event.actor == "prime"


def test_record_correct_payload(engine):
    payload = {"key": "value", "count": 42}
    event = engine.record("custom", "memory", "system", payload)
    assert event.payload == payload


def test_record_timestamp_is_utc_iso(engine):
    event = engine.record("adr_created", "governance", "tester", {})
    # Should parse without error
    dt = datetime.fromisoformat(event.timestamp)
    assert dt.tzinfo is not None


def test_record_default_severity_is_info(engine):
    event = engine.record("adr_created", "governance", "tester", {})
    assert event.severity == SEVERITY_INFO


def test_record_explicit_severity_warn(engine):
    event = engine.record("gate_review", "governance", "reviewer", {}, severity=SEVERITY_WARN)
    assert event.severity == SEVERITY_WARN


def test_record_explicit_severity_error(engine):
    event = engine.record("error_occurred", "immunity", "system", {}, severity=SEVERITY_ERROR)
    assert event.severity == SEVERITY_ERROR


def test_record_unknown_severity_defaults_to_info(engine):
    event = engine.record("custom", "governance", "tester", {}, severity="DEBUG")
    assert event.severity == SEVERITY_INFO


# ---------------------------------------------------------------------------
# get() tests
# ---------------------------------------------------------------------------


def test_get_returns_event_by_id(engine):
    recorded = engine.record("adr_created", "governance", "tester", {})
    fetched = engine.get(recorded.id)
    assert fetched is not None
    assert fetched.id == recorded.id


def test_get_missing_returns_none(engine):
    assert engine.get("nonexistent-id") is None


def test_get_persists_payload_correctly(engine):
    payload = {"nested": {"a": 1}, "list": [1, 2, 3]}
    recorded = engine.record("custom", "governance", "tester", payload)
    fetched = engine.get(recorded.id)
    assert fetched.payload == payload


# ---------------------------------------------------------------------------
# query() filter tests
# ---------------------------------------------------------------------------


def test_query_by_domain(engine):
    engine.record("adr_created", "governance", "tester", {})
    engine.record("adr_created", "immunity", "tester", {})
    results = engine.query(domain="governance")
    assert all(e.domain == "governance" for e in results)
    assert len(results) >= 1


def test_query_by_event_type(engine):
    engine.record("adr_created", "governance", "tester", {})
    engine.record("gate_review", "governance", "tester", {})
    results = engine.query(event_type="adr_created")
    assert all(e.event_type == "adr_created" for e in results)


def test_query_by_severity(engine):
    engine.record("adr_created", "governance", "tester", {}, severity=SEVERITY_WARN)
    engine.record("adr_created", "governance", "tester", {}, severity=SEVERITY_INFO)
    results = engine.query(severity=SEVERITY_WARN)
    assert all(e.severity == SEVERITY_WARN for e in results)


def test_query_since_filters_old_events(engine):
    engine.record("adr_created", "governance", "tester", {})
    after_ts = datetime.now(UTC).isoformat()
    time.sleep(0.01)
    engine.record("adr_created", "governance", "tester", {})
    results = engine.query(since=after_ts)
    # All results should have timestamp >= after_ts
    for e in results:
        assert e.timestamp >= after_ts


def test_query_limit_respected(engine):
    for _i in range(10):
        engine.record("adr_created", "governance", "tester", {})
    results = engine.query(limit=5)
    assert len(results) <= 5


def test_query_no_filter_returns_all(engine):
    for _ in range(3):
        engine.record("adr_created", "governance", "tester", {})
    results = engine.query(limit=100)
    assert len(results) >= 3


def test_query_combined_filters(engine):
    engine.record("adr_created", "governance", "tester", {}, severity=SEVERITY_ERROR)
    engine.record("gate_review", "governance", "tester", {}, severity=SEVERITY_ERROR)
    engine.record("adr_created", "immunity", "tester", {}, severity=SEVERITY_ERROR)
    results = engine.query(domain="governance", event_type="adr_created", severity=SEVERITY_ERROR)
    assert all(e.domain == "governance" and e.event_type == "adr_created" for e in results)


# ---------------------------------------------------------------------------
# count() tests
# ---------------------------------------------------------------------------


def test_count_empty_engine(engine):
    assert engine.count() == 0


def test_count_total(engine):
    engine.record("adr_created", "governance", "tester", {})
    engine.record("adr_created", "immunity", "tester", {})
    assert engine.count() == 2


def test_count_by_domain(engine):
    engine.record("adr_created", "governance", "tester", {})
    engine.record("adr_created", "governance", "tester", {})
    engine.record("adr_created", "immunity", "tester", {})
    assert engine.count(domain="governance") == 2
    assert engine.count(domain="immunity") == 1


# ---------------------------------------------------------------------------
# purge_before() tests
# ---------------------------------------------------------------------------


def test_purge_before_removes_old_events(engine):
    engine.record("adr_created", "governance", "tester", {})
    after_ts = datetime.now(UTC).isoformat()
    time.sleep(0.01)
    engine.record("adr_created", "governance", "tester", {})
    deleted = engine.purge_before(after_ts)
    assert deleted >= 1
    assert engine.count() >= 1  # newer event remains


def test_purge_before_returns_deleted_count(engine):
    engine.record("adr_created", "governance", "tester", {})
    engine.record("adr_created", "governance", "tester", {})
    future_ts = "2099-12-31T23:59:59+00:00"
    deleted = engine.purge_before(future_ts)
    assert deleted == 2


def test_purge_before_empty_no_error(engine):
    deleted = engine.purge_before("2099-12-31T23:59:59+00:00")
    assert deleted == 0


# ---------------------------------------------------------------------------
# SQLite persistence round-trip
# ---------------------------------------------------------------------------


def test_sqlite_persistence_roundtrip(tmp_path):
    db = str(tmp_path / "roundtrip.db")
    engine1 = AuditQueryEngine(db_path=db)
    recorded = engine1.record("adr_created", "governance", "tester", {"data": 1})

    engine2 = AuditQueryEngine(db_path=db)
    fetched = engine2.get(recorded.id)
    assert fetched is not None
    assert fetched.event_type == "adr_created"
    assert fetched.payload == {"data": 1}
