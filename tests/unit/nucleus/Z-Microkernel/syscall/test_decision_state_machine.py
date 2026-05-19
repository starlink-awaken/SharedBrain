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
# Test Decision State Machine ≡ Test
# 内涵 ≝ {Test, Decision, State, Machine}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestDecisionStateMachine)}
# 功能 ⊢ {Test_Decision, Decision_State, State_Init}
# =============================================================================

# ---
# domain: nucleus
# layer: test
# status: active
# ---

import pytest

from nucleus.Z_Microkernel.syscall.decision_state_machine import (
    DecisionStateMachine,
    ProposalState,
)
from nucleus.Z_Microkernel.syscall.durable_message_bridge import DurableMessageBridge
from nucleus.Z_Microkernel.syscall.role_policy_gate import RolePolicyDecision


@pytest.fixture()
def bridge() -> DurableMessageBridge:
    return DurableMessageBridge()


@pytest.fixture()
def sm(bridge: DurableMessageBridge) -> DecisionStateMachine:
    return DecisionStateMachine(bridge=bridge)


def _require_approval_decision() -> RolePolicyDecision:
    return RolePolicyDecision(
        allowed=False,
        effect="require_approval",
        reason="approval required",
        requires_approval=True,
        approval_type="human",
    )


def _deny_decision() -> RolePolicyDecision:
    return RolePolicyDecision(
        allowed=False,
        effect="deny",
        reason="explicit deny",
    )


class TestCreateProposal:
    def test_returns_valid_id(self, sm: DecisionStateMachine) -> None:
        pid = sm.create_proposal({"work_id": "w1"}, _require_approval_decision())
        assert pid.startswith("proposal:")
        assert len(pid) > len("proposal:")

    def test_proposal_starts_pending(self, sm: DecisionStateMachine) -> None:
        pid = sm.create_proposal({"work_id": "w1"}, _require_approval_decision())
        proposal = sm.get_proposal(pid)
        assert proposal is not None
        assert proposal["state"] == ProposalState.pending.value


class TestSubmitDecision:
    def test_approve(self, sm: DecisionStateMachine) -> None:
        pid = sm.create_proposal({"work_id": "w1"}, _require_approval_decision())
        record = sm.submit_decision(pid, "approved", "admin", "looks good")
        assert record["outcome"] == "approved"
        assert record["approver"] == "admin"
        assert record["proposal_id"] == pid
        proposal = sm.get_proposal(pid)
        assert proposal is not None
        assert proposal["state"] == ProposalState.approved.value

    def test_deny(self, sm: DecisionStateMachine) -> None:
        pid = sm.create_proposal({"work_id": "w1"}, _deny_decision())
        record = sm.submit_decision(pid, "denied", "security", "too risky")
        assert record["outcome"] == "rejected"
        assert record["reason"] == "too risky"
        proposal = sm.get_proposal(pid)
        assert proposal is not None
        assert proposal["state"] == ProposalState.denied.value

    def test_submit_on_nonexistent_raises(self, sm: DecisionStateMachine) -> None:
        with pytest.raises(ValueError, match="not found"):
            sm.submit_decision("proposal:missing", "approved", "x", "y")

    def test_submit_on_already_decided_raises(self, sm: DecisionStateMachine) -> None:
        pid = sm.create_proposal({"work_id": "w1"}, _require_approval_decision())
        sm.submit_decision(pid, "approved", "admin", "ok")
        with pytest.raises(ValueError, match="expected 'pending'"):
            sm.submit_decision(pid, "denied", "admin", "changed mind")


class TestGetProposal:
    def test_returns_stored_data(self, sm: DecisionStateMachine) -> None:
        ctx = {"work_id": "w1", "detail": "test"}
        pid = sm.create_proposal(ctx, _require_approval_decision())
        proposal = sm.get_proposal(pid)
        assert proposal is not None
        assert proposal["request_context"] == ctx
        assert proposal["gate_effect"] == "require_approval"
        assert proposal["requires_approval"] is True

    def test_returns_none_for_missing(self, sm: DecisionStateMachine) -> None:
        assert sm.get_proposal("proposal:nonexistent") is None


class TestCheckTimeout:
    def test_does_not_expire_fresh(self, sm: DecisionStateMachine) -> None:
        pid = sm.create_proposal({"work_id": "w1"}, _require_approval_decision())
        assert sm.check_timeout(pid, timeout_seconds=3600) is False
        proposal = sm.get_proposal(pid)
        assert proposal is not None
        assert proposal["state"] == ProposalState.pending.value

    def test_expires_stale_proposal(self, sm: DecisionStateMachine) -> None:
        pid = sm.create_proposal({"work_id": "w1"}, _require_approval_decision())
        expired = sm.check_timeout(pid, timeout_seconds=0)
        assert expired is True
        proposal = sm.get_proposal(pid)
        assert proposal is not None
        assert proposal["state"] == ProposalState.timed_out.value

    def test_noop_for_missing(self, sm: DecisionStateMachine) -> None:
        assert sm.check_timeout("proposal:ghost") is False

    def test_noop_for_already_decided(self, sm: DecisionStateMachine) -> None:
        pid = sm.create_proposal({"work_id": "w1"}, _require_approval_decision())
        sm.submit_decision(pid, "approved", "admin", "ok")
        assert sm.check_timeout(pid, timeout_seconds=0) is False


class TestListPending:
    def test_lists_only_pending(self, sm: DecisionStateMachine) -> None:
        p1 = sm.create_proposal({"work_id": "w1"}, _require_approval_decision())
        p2 = sm.create_proposal({"work_id": "w2"}, _require_approval_decision())
        sm.submit_decision(p1, "approved", "admin", "ok")

        pending = sm.list_pending()
        ids = [p["proposal_id"] for p in pending]
        assert p2 in ids
        assert p1 not in ids

    def test_empty_when_none(self, sm: DecisionStateMachine) -> None:
        assert sm.list_pending() == []
