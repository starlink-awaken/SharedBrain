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
# Test Rfc Lifecycle Manager ≡ Test
# 内涵 ≝ {Test, Rfc, Lifecycle, Manager}
# 外延 ≝ {e | e ∈ D-Governance ∧ implements(e, TestRfcLifecycleManager)}
# 功能 ⊢ {Test_Rfc, Rfc_Lifecycle, Lifecycle_Init}
# =============================================================================

# ---
# domain: D-Governance
# layer: test
# status: active
# ---

import pytest

from organs.D_Governance.organs.rfc_lifecycle_manager import (
    RFCLifecycleManager,
    RFCState,
)


@pytest.fixture
def mgr() -> RFCLifecycleManager:
    return RFCLifecycleManager()


def test_create_rfc(mgr: RFCLifecycleManager) -> None:
    rfc = mgr.create_rfc("Add logging", "alice")
    assert rfc.state == RFCState.DRAFT
    assert rfc.title == "Add logging"
    assert rfc.author == "alice"
    assert rfc.rfc_id.startswith("RFC-")


def test_create_rfc_with_body(mgr: RFCLifecycleManager) -> None:
    rfc = mgr.create_rfc("Refactor", "bob", body="Detailed plan")
    assert rfc.body == "Detailed plan"


def test_submit_for_review(mgr: RFCLifecycleManager) -> None:
    rfc = mgr.create_rfc("X", "alice")
    rfc = mgr.submit_for_review(rfc.rfc_id)
    assert rfc.state == RFCState.OPEN


def test_assign_reviewers(mgr: RFCLifecycleManager) -> None:
    rfc = mgr.create_rfc("X", "alice")
    mgr.submit_for_review(rfc.rfc_id)
    mgr.assign_reviewers(rfc.rfc_id, ["bob", "carol"])
    rfc = mgr.get_rfc(rfc.rfc_id)
    assert rfc.state == RFCState.REVIEWING
    assert rfc.reviewers == ["bob", "carol"]


def test_approve(mgr: RFCLifecycleManager) -> None:
    rfc = mgr.create_rfc("X", "alice")
    mgr.submit_for_review(rfc.rfc_id)
    mgr.assign_reviewers(rfc.rfc_id, ["bob"])
    rfc = mgr.approve(rfc.rfc_id, "bob")
    assert rfc.state == RFCState.APPROVED


def test_reject(mgr: RFCLifecycleManager) -> None:
    rfc = mgr.create_rfc("X", "alice")
    mgr.submit_for_review(rfc.rfc_id)
    mgr.assign_reviewers(rfc.rfc_id, ["bob"])
    rfc = mgr.reject(rfc.rfc_id, "not feasible")
    assert rfc.state == RFCState.REJECTED


def test_enforce(mgr: RFCLifecycleManager) -> None:
    rfc = mgr.create_rfc("X", "alice")
    mgr.submit_for_review(rfc.rfc_id)
    mgr.assign_reviewers(rfc.rfc_id, ["bob"])
    mgr.approve(rfc.rfc_id, "bob")
    rfc = mgr.enforce(rfc.rfc_id)
    assert rfc.state == RFCState.ENFORCED


def test_withdraw_from_draft(mgr: RFCLifecycleManager) -> None:
    rfc = mgr.create_rfc("X", "alice")
    rfc = mgr.withdraw(rfc.rfc_id)
    assert rfc.state == RFCState.WITHDRAWN


def test_withdraw_from_open(mgr: RFCLifecycleManager) -> None:
    rfc = mgr.create_rfc("X", "alice")
    mgr.submit_for_review(rfc.rfc_id)
    rfc = mgr.withdraw(rfc.rfc_id)
    assert rfc.state == RFCState.WITHDRAWN


def test_cannot_withdraw_enforced(mgr: RFCLifecycleManager) -> None:
    rfc = mgr.create_rfc("X", "alice")
    mgr.submit_for_review(rfc.rfc_id)
    mgr.assign_reviewers(rfc.rfc_id, ["bob"])
    mgr.approve(rfc.rfc_id, "bob")
    mgr.enforce(rfc.rfc_id)
    with pytest.raises(ValueError, match="Cannot withdraw"):
        mgr.withdraw(rfc.rfc_id)


def test_invalid_transition_draft_to_approved(mgr: RFCLifecycleManager) -> None:
    rfc = mgr.create_rfc("X", "alice")
    with pytest.raises(ValueError, match="Invalid transition"):
        mgr.approve(rfc.rfc_id, "bob")


def test_invalid_transition_open_to_approved(mgr: RFCLifecycleManager) -> None:
    rfc = mgr.create_rfc("X", "alice")
    mgr.submit_for_review(rfc.rfc_id)
    with pytest.raises(ValueError, match="Invalid transition"):
        mgr.approve(rfc.rfc_id, "bob")


def test_get_rfc_not_found(mgr: RFCLifecycleManager) -> None:
    assert mgr.get_rfc("nonexistent") is None


def test_list_rfcs(mgr: RFCLifecycleManager) -> None:
    mgr.create_rfc("A", "alice")
    mgr.create_rfc("B", "bob")
    assert len(mgr.list_rfcs()) == 2


def test_list_rfcs_by_state(mgr: RFCLifecycleManager) -> None:
    rfc1 = mgr.create_rfc("A", "alice")
    mgr.create_rfc("B", "bob")
    mgr.submit_for_review(rfc1.rfc_id)
    assert len(mgr.list_rfcs(RFCState.DRAFT)) == 1
    assert len(mgr.list_rfcs(RFCState.OPEN)) == 1


def test_transition_history(mgr: RFCLifecycleManager) -> None:
    rfc = mgr.create_rfc("X", "alice")
    mgr.submit_for_review(rfc.rfc_id)
    mgr.assign_reviewers(rfc.rfc_id, ["bob"])
    history = mgr.get_transition_history(rfc.rfc_id)
    assert len(history) == 3
    assert history[0]["to"] == "draft"
    assert history[1]["to"] == "open"
    assert history[2]["to"] == "reviewing"


def test_get_or_raise_not_found(mgr: RFCLifecycleManager) -> None:
    with pytest.raises(KeyError):
        mgr.submit_for_review("nonexistent")
