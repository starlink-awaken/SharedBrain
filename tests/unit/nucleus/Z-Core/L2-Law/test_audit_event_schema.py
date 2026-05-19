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
# Test Audit Event Schema ≡ Test
# 内涵 ≝ {Test, Audit, Event, Schema}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestAuditEventSchema)}
# 功能 ⊢ {Test_Audit, Audit_Event, Event_Init}
# =============================================================================

# ---
# domain: Z-Core
# layer: law
# status: active
# ---
"""Tests for audit_event_schema — AuditEvent and AuditQuery."""

import time

from nucleus.Z_Core.L2_Law.audit_event_schema import AuditEvent, AuditQuery

# ---------------------------------------------------------------------------
# AuditEvent dataclass
# ---------------------------------------------------------------------------

class TestAuditEvent:
    def test_creation_required(self) -> None:
        ev = AuditEvent(
            event_id="e1",
            timestamp=1000.0,
            actor="alice",
            action="deploy",
            resource="bos://prod/service-a",
            outcome="success",
        )
        assert ev.event_id == "e1"
        assert ev.timestamp == 1000.0
        assert ev.actor == "alice"
        assert ev.action == "deploy"
        assert ev.resource == "bos://prod/service-a"
        assert ev.outcome == "success"

    def test_default_details(self) -> None:
        ev = AuditEvent("e2", 0.0, "a", "b", "c", "success")
        assert ev.details == {}

    def test_details_isolation(self) -> None:
        a = AuditEvent("e3", 0.0, "a", "b", "c", "success")
        b = AuditEvent("e4", 0.0, "a", "b", "c", "denied")
        a.details["x"] = 1
        assert "x" not in b.details

    def test_custom_details(self) -> None:
        ev = AuditEvent("e5", 0.0, "a", "b", "c", "error", details={"code": 500})
        assert ev.details["code"] == 500

    def test_outcome_values(self) -> None:
        for outcome in ("success", "denied", "error"):
            ev = AuditEvent("e", 0.0, "a", "b", "c", outcome)
            assert ev.outcome == outcome

    def test_equality(self) -> None:
        a = AuditEvent("e6", 1.0, "a", "b", "c", "success")
        b = AuditEvent("e6", 1.0, "a", "b", "c", "success")
        assert a == b

    def test_inequality(self) -> None:
        a = AuditEvent("e6", 1.0, "a", "b", "c", "success")
        b = AuditEvent("e7", 1.0, "a", "b", "c", "success")
        assert a != b

    def test_timestamp_real_value(self) -> None:
        now = time.time()
        ev = AuditEvent("e8", now, "actor", "act", "res", "success")
        assert ev.timestamp == now


# ---------------------------------------------------------------------------
# AuditQuery dataclass
# ---------------------------------------------------------------------------

class TestAuditQuery:
    def test_all_defaults(self) -> None:
        q = AuditQuery()
        assert q.actor is None
        assert q.action is None
        assert q.resource is None
        assert q.since is None
        assert q.until is None
        assert q.limit == 100

    def test_custom_actor(self) -> None:
        q = AuditQuery(actor="bob")
        assert q.actor == "bob"

    def test_custom_action(self) -> None:
        q = AuditQuery(action="delete")
        assert q.action == "delete"

    def test_custom_resource(self) -> None:
        q = AuditQuery(resource="bos://db/*")
        assert q.resource == "bos://db/*"

    def test_time_range(self) -> None:
        q = AuditQuery(since=100.0, until=200.0)
        assert q.since == 100.0
        assert q.until == 200.0

    def test_custom_limit(self) -> None:
        q = AuditQuery(limit=50)
        assert q.limit == 50

    def test_full_query(self) -> None:
        q = AuditQuery(
            actor="alice",
            action="write",
            resource="bos://storage",
            since=0.0,
            until=999.0,
            limit=10,
        )
        assert q.actor == "alice"
        assert q.action == "write"
        assert q.resource == "bos://storage"
        assert q.since == 0.0
        assert q.until == 999.0
        assert q.limit == 10

    def test_equality(self) -> None:
        a = AuditQuery(actor="x", limit=10)
        b = AuditQuery(actor="x", limit=10)
        assert a == b
