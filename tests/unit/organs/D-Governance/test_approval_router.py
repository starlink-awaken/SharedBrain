"""
---
Type: TestSuite
Status: ACTIVE
Version: 1.0.0
Authority: EC-7/PB-3
Domain: D-Governance
Keywords: [approval, routing, committee, decision, governance]
---
"""

from __future__ import annotations

import importlib.util

# =============================================================================
# Tests for organs/D_Governance/organs/approval_router.py
# Target: 25+ tests covering submit, route, decide, list, history
# =============================================================================
import tempfile
import time
import uuid
from importlib import import_module
from pathlib import Path

import pytest

if __package__ in {None, ""}:
    bootstrap_path = Path(__file__).with_name("bootstrap.py")
    spec = importlib.util.spec_from_file_location(
        "tests_unit_organs_bootstrap",
        bootstrap_path,
    )
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load bootstrap helper from {bootstrap_path}")
    bootstrap_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bootstrap_module)
    ensure_project_root_on_sys_path = bootstrap_module.ensure_project_root_on_sys_path
else:
    ensure_project_root_on_sys_path = import_module(
        f"{__package__}.bootstrap"
    ).ensure_project_root_on_sys_path

ROOT = ensure_project_root_on_sys_path(Path(__file__).resolve().parents[4])

from organs.D_Governance.organs.approval_router import (
    STATUS_APPROVED,
    STATUS_CANCELLED,
    STATUS_PENDING,
    STATUS_REJECTED,
    STATUS_ROUTED,
    ApprovalRequest,
    ApprovalRouter,
)

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture()
def router() -> ApprovalRouter:
    """Fresh in-memory ApprovalRouter for each test."""
    return ApprovalRouter()


@pytest.fixture()
def router_with_request(router: ApprovalRouter):
    """Router that already has one pending request."""
    req = router.submit_request("architecture", {"title": "Use async I/O"}, "team-forge")
    return router, req


# ---------------------------------------------------------------------------
# 1. submit_request — basic creation
# ---------------------------------------------------------------------------


class TestSubmitRequest:
    def test_returns_approval_request_instance(self, router):
        req = router.submit_request("budget", {}, "team-a")
        assert isinstance(req, ApprovalRequest)

    def test_initial_status_is_pending(self, router):
        req = router.submit_request("budget", {}, "team-a")
        assert req.status == STATUS_PENDING

    def test_request_has_unique_id(self, router):
        r1 = router.submit_request("budget", {}, "team-a")
        r2 = router.submit_request("budget", {}, "team-b")
        assert r1.id != r2.id

    def test_id_is_valid_uuid(self, router):
        req = router.submit_request("policy", {}, "team-a")
        parsed = uuid.UUID(req.id)
        assert str(parsed) == req.id

    def test_request_type_stored(self, router):
        req = router.submit_request("architecture", {"detail": "x"}, "team-a")
        assert req.type == "architecture"

    def test_payload_stored(self, router):
        payload = {"title": "RFC-42", "priority": "high"}
        req = router.submit_request("policy", payload, "team-a")
        assert req.payload == payload

    def test_requester_stored(self, router):
        req = router.submit_request("budget", {}, "squad-thunder")
        assert req.requester == "squad-thunder"

    def test_committee_id_is_none_initially(self, router):
        req = router.submit_request("budget", {}, "team-a")
        assert req.committee_id is None

    def test_created_at_is_set(self, router):
        req = router.submit_request("budget", {}, "team-a")
        assert req.created_at is not None

    def test_empty_request_type_raises(self, router):
        with pytest.raises(ValueError, match="request_type"):
            router.submit_request("", {}, "team-a")

    def test_empty_requester_raises(self, router):
        with pytest.raises(ValueError, match="requester"):
            router.submit_request("budget", {}, "")

    def test_whitespace_request_type_raises(self, router):
        with pytest.raises(ValueError):
            router.submit_request("   ", {}, "team-a")

    def test_request_stored_and_retrievable(self, router):
        req = router.submit_request("policy", {"x": 1}, "team-a")
        retrieved = router.get_request(req.id)
        assert retrieved is not None
        assert retrieved.id == req.id

    def test_payload_is_independent_copy(self, router):
        original = {"key": "value"}
        req = router.submit_request("policy", original, "team-a")
        original["key"] = "mutated"
        assert req.payload["key"] == "value"  # not affected by mutation


# ---------------------------------------------------------------------------
# 2. route_to_committee
# ---------------------------------------------------------------------------


class TestRouteToCommittee:
    def test_route_sets_committee_id(self, router_with_request):
        router, req = router_with_request
        router.route_to_committee(req.id, "cto-committee")
        updated = router.get_request(req.id)
        assert updated.committee_id == "cto-committee"

    def test_route_sets_status_to_routed(self, router_with_request):
        router, req = router_with_request
        router.route_to_committee(req.id, "arch-board")
        updated = router.get_request(req.id)
        assert updated.status == STATUS_ROUTED

    def test_route_returns_true_on_success(self, router_with_request):
        router, req = router_with_request
        result = router.route_to_committee(req.id, "arch-board")
        assert result is True

    def test_route_returns_false_for_unknown_id(self, router):
        result = router.route_to_committee("nonexistent-id", "committee-x")
        assert result is False

    def test_route_already_approved_returns_false(self, router_with_request):
        router, req = router_with_request
        router.route_to_committee(req.id, "committee-a")
        router.record_decision(req.id, "approved", "Good", "@Prime")
        result = router.route_to_committee(req.id, "committee-b")
        assert result is False

    def test_route_records_routing_decision_in_history(self, router_with_request):
        router, req = router_with_request
        router.route_to_committee(req.id, "cto-committee")
        history = router.get_decision_history(req.id)
        assert len(history) == 1
        assert history[0].decision == "routed"

    def test_empty_committee_id_raises(self, router_with_request):
        router, req = router_with_request
        with pytest.raises(ValueError, match="committee_id"):
            router.route_to_committee(req.id, "")


# ---------------------------------------------------------------------------
# 3. record_decision
# ---------------------------------------------------------------------------


class TestRecordDecision:
    def test_approved_sets_status(self, router_with_request):
        router, req = router_with_request
        router.route_to_committee(req.id, "cto-committee")
        router.record_decision(req.id, "approved", "Looks great", "@Prime")
        updated = router.get_request(req.id)
        assert updated.status == STATUS_APPROVED

    def test_rejected_sets_status(self, router_with_request):
        router, req = router_with_request
        router.route_to_committee(req.id, "cto-committee")
        router.record_decision(req.id, "rejected", "Needs more work", "@Prime")
        updated = router.get_request(req.id)
        assert updated.status == STATUS_REJECTED

    def test_record_decision_returns_true_on_success(self, router_with_request):
        router, req = router_with_request
        router.route_to_committee(req.id, "committee-x")
        result = router.record_decision(req.id, "approved", "LGTM", "@Prime")
        assert result is True

    def test_record_decision_returns_false_for_unknown_id(self, router):
        result = router.record_decision("no-such-id", "approved", "LGTM", "@Prime")
        assert result is False

    def test_cannot_decide_from_pending_directly(self, router_with_request):
        router, req = router_with_request
        # approved not reachable from pending (must route first)
        result = router.record_decision(req.id, "approved", "LGTM", "@Prime")
        assert result is False

    def test_invalid_decision_value_raises(self, router_with_request):
        router, req = router_with_request
        with pytest.raises(ValueError):
            router.record_decision(req.id, "maybe", "unsure", "@Prime")

    def test_empty_reason_raises(self, router_with_request):
        router, req = router_with_request
        router.route_to_committee(req.id, "committee-x")
        with pytest.raises(ValueError, match="reason"):
            router.record_decision(req.id, "approved", "", "@Prime")

    def test_empty_approver_raises(self, router_with_request):
        router, req = router_with_request
        router.route_to_committee(req.id, "committee-x")
        with pytest.raises(ValueError, match="approver"):
            router.record_decision(req.id, "approved", "OK", "")

    def test_cancelled_from_pending_is_valid(self, router_with_request):
        router, req = router_with_request
        result = router.record_decision(req.id, "cancelled", "No longer needed", "team-a")
        assert result is True
        updated = router.get_request(req.id)
        assert updated.status == STATUS_CANCELLED

    def test_decision_case_insensitive(self, router_with_request):
        router, req = router_with_request
        router.route_to_committee(req.id, "committee-x")
        result = router.record_decision(req.id, "APPROVED", "Fine", "@Prime")
        assert result is True
        updated = router.get_request(req.id)
        assert updated.status == STATUS_APPROVED


# ---------------------------------------------------------------------------
# 4. get_pending_requests
# ---------------------------------------------------------------------------


class TestGetPendingRequests:
    def test_returns_pending_requests(self, router):
        r1 = router.submit_request("budget", {}, "team-a")
        r2 = router.submit_request("policy", {}, "team-b")
        pending = router.get_pending_requests()
        ids = {r.id for r in pending}
        assert r1.id in ids
        assert r2.id in ids

    def test_does_not_return_approved_requests(self, router):
        req = router.submit_request("budget", {}, "team-a")
        router.route_to_committee(req.id, "committee-x")
        router.record_decision(req.id, "approved", "OK", "@Prime")
        pending = router.get_pending_requests()
        ids = {r.id for r in pending}
        assert req.id not in ids

    def test_does_not_return_rejected_requests(self, router):
        req = router.submit_request("budget", {}, "team-a")
        router.route_to_committee(req.id, "committee-x")
        router.record_decision(req.id, "rejected", "Too costly", "@Prime")
        pending = router.get_pending_requests()
        ids = {r.id for r in pending}
        assert req.id not in ids

    def test_domain_filter_returns_matching_type(self, router):
        router.submit_request("architecture", {}, "team-a")
        router.submit_request("budget", {}, "team-b")
        arch = router.get_pending_requests(domain="architecture")
        assert all(r.type == "architecture" for r in arch)

    def test_domain_filter_case_insensitive(self, router):
        router.submit_request("Architecture", {}, "team-a")
        results = router.get_pending_requests(domain="architecture")
        assert len(results) >= 1

    def test_domain_filter_returns_empty_for_nonexistent_type(self, router):
        router.submit_request("budget", {}, "team-a")
        results = router.get_pending_requests(domain="unknown-domain")
        assert results == []

    def test_includes_routed_requests(self, router):
        req = router.submit_request("policy", {}, "team-a")
        router.route_to_committee(req.id, "cto-committee")
        pending = router.get_pending_requests()
        ids = {r.id for r in pending}
        assert req.id in ids

    def test_sorted_by_creation_time(self, router):
        r1 = router.submit_request("budget", {}, "team-a")
        time.sleep(0.01)
        r2 = router.submit_request("budget", {}, "team-b")
        pending = router.get_pending_requests()
        idx_r1 = next(i for i, r in enumerate(pending) if r.id == r1.id)
        idx_r2 = next(i for i, r in enumerate(pending) if r.id == r2.id)
        assert idx_r1 < idx_r2


# ---------------------------------------------------------------------------
# 5. get_decision_history
# ---------------------------------------------------------------------------


class TestGetDecisionHistory:
    def test_empty_history_before_any_decisions(self, router_with_request):
        router, req = router_with_request
        history = router.get_decision_history(req.id)
        assert history == []

    def test_history_contains_routing_event(self, router_with_request):
        router, req = router_with_request
        router.route_to_committee(req.id, "committee-a")
        history = router.get_decision_history(req.id)
        assert len(history) == 1
        assert history[0].decision == "routed"

    def test_history_contains_approval_event(self, router_with_request):
        router, req = router_with_request
        router.route_to_committee(req.id, "committee-a")
        router.record_decision(req.id, "approved", "Good work", "@Prime")
        history = router.get_decision_history(req.id)
        assert len(history) == 2
        decisions = [d.decision for d in history]
        assert "approved" in decisions

    def test_history_returns_empty_list_for_unknown_id(self, router):
        assert router.get_decision_history("nonexistent") == []

    def test_decision_records_approver(self, router_with_request):
        router, req = router_with_request
        router.route_to_committee(req.id, "committee-a")
        router.record_decision(req.id, "rejected", "Not now", "@CTO")
        history = router.get_decision_history(req.id)
        decision_event = next(d for d in history if d.decision == "rejected")
        assert decision_event.approver == "@CTO"

    def test_decision_records_reason(self, router_with_request):
        router, req = router_with_request
        router.route_to_committee(req.id, "committee-a")
        router.record_decision(req.id, "approved", "Aligns with Q3 goals", "@Prime")
        history = router.get_decision_history(req.id)
        decision_event = next(d for d in history if d.decision == "approved")
        assert decision_event.reason == "Aligns with Q3 goals"


# ---------------------------------------------------------------------------
# 6. Full lifecycle tests
# ---------------------------------------------------------------------------


class TestFullApprovalLifecycle:
    def test_full_approval_lifecycle(self, router):
        """submit → route → approve — complete happy path."""
        # SUBMIT
        req = router.submit_request(
            "architecture",
            {"title": "Migrate to async workers", "rfc": "RFC-007"},
            "team-forge",
        )
        assert req.status == STATUS_PENDING

        # ROUTE
        routed = router.route_to_committee(req.id, "architecture-committee")
        assert routed is True
        assert router.get_request(req.id).status == STATUS_ROUTED

        # APPROVE
        decided = router.record_decision(
            req.id, "approved", "Architecture approved unanimously", "@CTO"
        )
        assert decided is True
        final = router.get_request(req.id)
        assert final.status == STATUS_APPROVED

        # HISTORY
        history = router.get_decision_history(req.id)
        assert len(history) == 2  # routing + approval
        assert history[-1].decision == "approved"

        # NOT IN PENDING
        pending = router.get_pending_requests()
        assert not any(r.id == req.id for r in pending)

    def test_full_rejection_lifecycle(self, router):
        """submit → route → reject — complete rejection path."""
        req = router.submit_request(
            "budget",
            {"amount": 500_000, "purpose": "New data centre"},
            "finance-team",
        )
        assert req.status == STATUS_PENDING

        router.route_to_committee(req.id, "finance-committee")
        assert router.get_request(req.id).status == STATUS_ROUTED

        router.record_decision(
            req.id, "rejected", "Over budget for current quarter", "@CFO"
        )
        final = router.get_request(req.id)
        assert final.status == STATUS_REJECTED

        history = router.get_decision_history(req.id)
        rejected_event = next(d for d in history if d.decision == "rejected")
        assert rejected_event.approver == "@CFO"
        assert "budget" in rejected_event.reason.lower()

    def test_cancellation_from_pending(self, router):
        """submit → cancel without routing — valid shortcut."""
        req = router.submit_request("policy", {"note": "Withdrawn"}, "team-a")
        result = router.cancel_request(req.id, "Requester withdrew", "team-a")
        assert result is True
        assert router.get_request(req.id).status == STATUS_CANCELLED

    def test_multiple_requests_independent(self, router):
        """Two parallel requests do not interfere with each other."""
        r1 = router.submit_request("architecture", {}, "team-a")
        r2 = router.submit_request("budget", {}, "team-b")

        router.route_to_committee(r1.id, "arch-board")
        router.record_decision(r1.id, "approved", "LGTM", "@CTO")

        # r2 should still be pending
        assert router.get_request(r2.id).status == STATUS_PENDING
        pending = router.get_pending_requests()
        assert any(r.id == r2.id for r in pending)

    def test_is_terminal_prevents_further_transitions(self, router):
        req = router.submit_request("policy", {}, "team-a")
        router.route_to_committee(req.id, "committee-x")
        router.record_decision(req.id, "approved", "Done", "@Prime")

        # Cannot re-route after approval
        result = router.route_to_committee(req.id, "committee-y")
        assert result is False

        # Cannot record another decision after approval
        result2 = router.record_decision(req.id, "rejected", "Overruled", "@CPO")
        assert result2 is False


# ---------------------------------------------------------------------------
# 7. SQLite persistence
# ---------------------------------------------------------------------------


class TestSQLitePersistence:
    def test_request_survives_reload(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = f"{tmpdir}/approvals.db"

            # Write
            router1 = ApprovalRouter(db_path=db_path)
            req = router1.submit_request("architecture", {"v": 1}, "team-a")
            req_id = req.id
            router1.close()

            # Read with a fresh instance — re-hydration is in-memory so we
            # just verify the DB file was created correctly by querying directly
            import sqlite3 as sqlite3_mod

            conn = sqlite3_mod.connect(db_path)
            rows = conn.execute(
                "SELECT id, status FROM approval_requests WHERE id=?", (req_id,)
            ).fetchall()
            conn.close()
            assert len(rows) == 1
            assert rows[0][0] == req_id
            assert rows[0][1] == STATUS_PENDING

    def test_decision_persisted_to_db(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = f"{tmpdir}/approvals.db"
            router = ApprovalRouter(db_path=db_path)
            req = router.submit_request("budget", {}, "team-a")
            router.route_to_committee(req.id, "finance-committee")
            router.record_decision(req.id, "approved", "Budget OK", "@CFO")
            router.close()

            import sqlite3 as sqlite3_mod

            conn = sqlite3_mod.connect(db_path)
            rows = conn.execute(
                "SELECT decision FROM approval_decisions WHERE request_id=?",
                (req.id,),
            ).fetchall()
            conn.close()
            decisions = [r[0] for r in rows]
            assert "approved" in decisions
