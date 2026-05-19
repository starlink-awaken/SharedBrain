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
# Test Governance Contracts ≡ Test
# 内涵 ≝ {Test, Governance, Contracts}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestGovernanceContracts)}
# 功能 ⊢ {Test_Governance, Governance_Contracts, Contracts_Init}
# =============================================================================

# ---
# domain: Z-Core
# layer: law
# status: active
# ---
"""Tests for governance_contracts — ABCs and data models."""

import pytest

from nucleus.Z_Core.L2_Law.governance_contracts import (
    DecisionRequest,
    DecisionResult,
    DecisionStatus,
    IConsensusMechanism,
    IDecisionAuditor,
    IPolicyEngine,
)

# ---------------------------------------------------------------------------
# DecisionStatus enum
# ---------------------------------------------------------------------------

class TestDecisionStatus:
    def test_pending_value(self) -> None:
        assert DecisionStatus.PENDING.value == "pending"

    def test_approved_value(self) -> None:
        assert DecisionStatus.APPROVED.value == "approved"

    def test_rejected_value(self) -> None:
        assert DecisionStatus.REJECTED.value == "rejected"

    def test_escalated_value(self) -> None:
        assert DecisionStatus.ESCALATED.value == "escalated"

    def test_member_count(self) -> None:
        assert len(DecisionStatus) == 4

    def test_enum_identity(self) -> None:
        assert DecisionStatus("pending") is DecisionStatus.PENDING


# ---------------------------------------------------------------------------
# DecisionRequest dataclass
# ---------------------------------------------------------------------------

class TestDecisionRequest:
    def test_creation_required_fields(self) -> None:
        req = DecisionRequest(
            request_id="r1",
            request_type="deploy",
            payload={"env": "prod"},
            requester="alice",
        )
        assert req.request_id == "r1"
        assert req.request_type == "deploy"
        assert req.payload == {"env": "prod"}
        assert req.requester == "alice"

    def test_default_priority(self) -> None:
        req = DecisionRequest("r2", "scale", {}, "bob")
        assert req.priority == 0

    def test_custom_priority(self) -> None:
        req = DecisionRequest("r3", "scale", {}, "bob", priority=5)
        assert req.priority == 5

    def test_payload_mutation_independence(self) -> None:
        payload: dict = {"a": 1}
        req = DecisionRequest("r4", "t", payload, "u")
        payload["b"] = 2
        assert "b" in req.payload  # dataclass stores reference

    def test_equality(self) -> None:
        a = DecisionRequest("r5", "t", {}, "u")
        b = DecisionRequest("r5", "t", {}, "u")
        assert a == b

    def test_inequality(self) -> None:
        a = DecisionRequest("r5", "t", {}, "u")
        b = DecisionRequest("r6", "t", {}, "u")
        assert a != b


# ---------------------------------------------------------------------------
# DecisionResult dataclass
# ---------------------------------------------------------------------------

class TestDecisionResult:
    def test_creation_required_fields(self) -> None:
        res = DecisionResult(
            request_id="r1",
            status=DecisionStatus.APPROVED,
        )
        assert res.request_id == "r1"
        assert res.status is DecisionStatus.APPROVED

    def test_defaults(self) -> None:
        res = DecisionResult("r2", DecisionStatus.PENDING)
        assert res.reason == ""
        assert res.decided_by == ""
        assert res.metadata == {}

    def test_metadata_default_factory(self) -> None:
        a = DecisionResult("r3", DecisionStatus.PENDING)
        b = DecisionResult("r4", DecisionStatus.PENDING)
        assert a.metadata is not b.metadata

    def test_full_fields(self) -> None:
        res = DecisionResult(
            request_id="r5",
            status=DecisionStatus.REJECTED,
            reason="budget exceeded",
            decided_by="system",
            metadata={"code": 403},
        )
        assert res.reason == "budget exceeded"
        assert res.decided_by == "system"
        assert res.metadata["code"] == 403

    def test_equality(self) -> None:
        a = DecisionResult("r6", DecisionStatus.APPROVED, reason="ok")
        b = DecisionResult("r6", DecisionStatus.APPROVED, reason="ok")
        assert a == b


# ---------------------------------------------------------------------------
# IPolicyEngine ABC
# ---------------------------------------------------------------------------

class _StubPolicyEngine(IPolicyEngine):
    """Concrete stub for testing the ABC contract."""

    def __init__(self) -> None:
        self._policies: dict = {}

    def register_policy(self, policy_id: str, rules: dict) -> bool:
        self._policies[policy_id] = rules
        return True

    def evaluate(self, context: dict) -> bool:
        return bool(self._policies)

    def list_policies(self) -> list[str]:
        return list(self._policies)


class TestIPolicyEngine:
    def test_cannot_instantiate_abc(self) -> None:
        with pytest.raises(TypeError):
            IPolicyEngine()  # type: ignore[abstract]

    def test_stub_is_instance(self) -> None:
        eng = _StubPolicyEngine()
        assert isinstance(eng, IPolicyEngine)

    def test_register_and_list(self) -> None:
        eng = _StubPolicyEngine()
        assert eng.register_policy("p1", {"max": 10}) is True
        assert "p1" in eng.list_policies()

    def test_evaluate_empty(self) -> None:
        eng = _StubPolicyEngine()
        assert eng.evaluate({}) is False

    def test_evaluate_with_policy(self) -> None:
        eng = _StubPolicyEngine()
        eng.register_policy("p1", {})
        assert eng.evaluate({}) is True


# ---------------------------------------------------------------------------
# IDecisionAuditor ABC
# ---------------------------------------------------------------------------

class _StubAuditor(IDecisionAuditor):
    def __init__(self) -> None:
        self._store: dict[str, DecisionResult] = {}
        self._counter = 0

    def record_decision(self, result: DecisionResult) -> str:
        self._counter += 1
        audit_id = f"audit-{self._counter}"
        self._store[audit_id] = result
        return audit_id

    def query_decisions(self, filters: dict) -> list[DecisionResult]:
        return list(self._store.values())

    def get_decision(self, decision_id: str) -> DecisionResult | None:
        return self._store.get(decision_id)


class TestIDecisionAuditor:
    def test_cannot_instantiate_abc(self) -> None:
        with pytest.raises(TypeError):
            IDecisionAuditor()  # type: ignore[abstract]

    def test_stub_is_instance(self) -> None:
        assert isinstance(_StubAuditor(), IDecisionAuditor)

    def test_record_and_get(self) -> None:
        auditor = _StubAuditor()
        result = DecisionResult("r1", DecisionStatus.APPROVED)
        audit_id = auditor.record_decision(result)
        assert audit_id == "audit-1"
        assert auditor.get_decision(audit_id) is result

    def test_get_missing_returns_none(self) -> None:
        auditor = _StubAuditor()
        assert auditor.get_decision("nonexistent") is None

    def test_query_returns_all(self) -> None:
        auditor = _StubAuditor()
        r1 = DecisionResult("r1", DecisionStatus.APPROVED)
        r2 = DecisionResult("r2", DecisionStatus.REJECTED)
        auditor.record_decision(r1)
        auditor.record_decision(r2)
        results = auditor.query_decisions({})
        assert len(results) == 2


# ---------------------------------------------------------------------------
# IConsensusMechanism ABC
# ---------------------------------------------------------------------------

class _StubConsensus(IConsensusMechanism):
    def __init__(self, threshold: float = 0.51) -> None:
        self._threshold = threshold
        self._votes: dict[str, list[tuple[str, bool]]] = {}

    def submit_vote(self, proposal_id: str, voter: str, vote: bool, reason: str = "") -> None:
        self._votes.setdefault(proposal_id, []).append((voter, vote))

    def tally(self, proposal_id: str) -> DecisionResult:
        votes = self._votes.get(proposal_id, [])
        yes = sum(1 for _, v in votes if v)
        total = len(votes)
        passed = total > 0 and (yes / total) >= self._threshold
        return DecisionResult(
            request_id=proposal_id,
            status=DecisionStatus.APPROVED if passed else DecisionStatus.REJECTED,
        )

    def get_quorum_threshold(self) -> float:
        return self._threshold


class TestIConsensusMechanism:
    def test_cannot_instantiate_abc(self) -> None:
        with pytest.raises(TypeError):
            IConsensusMechanism()  # type: ignore[abstract]

    def test_stub_is_instance(self) -> None:
        assert isinstance(_StubConsensus(), IConsensusMechanism)

    def test_threshold(self) -> None:
        cm = _StubConsensus(0.67)
        assert cm.get_quorum_threshold() == 0.67

    def test_vote_and_tally_approved(self) -> None:
        cm = _StubConsensus(0.5)
        cm.submit_vote("p1", "alice", True)
        cm.submit_vote("p1", "bob", True)
        cm.submit_vote("p1", "carol", False)
        result = cm.tally("p1")
        assert result.status is DecisionStatus.APPROVED

    def test_vote_and_tally_rejected(self) -> None:
        cm = _StubConsensus(0.8)
        cm.submit_vote("p1", "alice", True)
        cm.submit_vote("p1", "bob", False)
        cm.submit_vote("p1", "carol", False)
        result = cm.tally("p1")
        assert result.status is DecisionStatus.REJECTED

    def test_tally_empty_rejected(self) -> None:
        cm = _StubConsensus()
        result = cm.tally("no-votes")
        assert result.status is DecisionStatus.REJECTED
