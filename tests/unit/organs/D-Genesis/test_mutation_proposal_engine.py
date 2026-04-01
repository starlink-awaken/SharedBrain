# ---
# domain: D-Genesis
# layer: test
# status: active
# ---
from __future__ import annotations

import pytest

from organs.D_Genesis.organs.mutation_proposal_engine import (
    MutationProposal,
    MutationProposalEngine,
    MutationType,
)


@pytest.fixture
def engine() -> MutationProposalEngine:
    return MutationProposalEngine()


def test_propose_creates_proposal(engine: MutationProposalEngine) -> None:
    p = engine.propose(MutationType.ADDITIVE, "moduleA", "add feature X")
    assert isinstance(p, MutationProposal)
    assert p.mutation_type == MutationType.ADDITIVE
    assert p.target == "moduleA"
    assert p.status == "proposed"


def test_propose_with_impact_and_risk(engine: MutationProposalEngine) -> None:
    p = engine.propose(MutationType.STRUCTURAL, "core", "refactor", expected_impact=0.8, risk_level="high")
    assert p.expected_impact == 0.8
    assert p.risk_level == "high"


def test_evaluate_returns_assessment(engine: MutationProposalEngine) -> None:
    p = engine.propose(MutationType.ADDITIVE, "moduleA", "add feature")
    result = engine.evaluate(p.proposal_id)
    assert "risk_score" in result
    assert "feasibility" in result
    assert "recommendation" in result


def test_evaluate_unknown_raises(engine: MutationProposalEngine) -> None:
    with pytest.raises(KeyError):
        engine.evaluate("nonexistent")


def test_approve_proposal(engine: MutationProposalEngine) -> None:
    p = engine.propose(MutationType.ADDITIVE, "moduleA", "add feature")
    approved = engine.approve(p.proposal_id)
    assert approved.status == "approved"


def test_reject_proposal(engine: MutationProposalEngine) -> None:
    p = engine.propose(MutationType.SUBTRACTIVE, "moduleB", "remove old code")
    rejected = engine.reject(p.proposal_id, "too risky")
    assert rejected.status == "rejected"
    assert rejected.reject_reason == "too risky"


def test_approve_already_rejected_raises(engine: MutationProposalEngine) -> None:
    p = engine.propose(MutationType.ADDITIVE, "moduleA", "add feature")
    engine.reject(p.proposal_id, "nope")
    with pytest.raises(ValueError):
        engine.approve(p.proposal_id)


def test_execute_approved_proposal(engine: MutationProposalEngine) -> None:
    p = engine.propose(MutationType.TRANSFORMATIVE, "moduleC", "transform data")
    engine.approve(p.proposal_id)
    result = engine.execute(p.proposal_id)
    assert result["status"] == "executed"
    assert engine.get_proposal(p.proposal_id).status == "executed"


def test_execute_unapproved_raises(engine: MutationProposalEngine) -> None:
    p = engine.propose(MutationType.ADDITIVE, "moduleA", "add feature")
    with pytest.raises(ValueError):
        engine.execute(p.proposal_id)


def test_list_proposals_all(engine: MutationProposalEngine) -> None:
    engine.propose(MutationType.ADDITIVE, "a", "desc1")
    engine.propose(MutationType.SUBTRACTIVE, "b", "desc2")
    assert len(engine.list_proposals()) == 2


def test_list_proposals_by_status(engine: MutationProposalEngine) -> None:
    p1 = engine.propose(MutationType.ADDITIVE, "a", "desc1")
    engine.propose(MutationType.SUBTRACTIVE, "b", "desc2")
    engine.approve(p1.proposal_id)
    assert len(engine.list_proposals(status="approved")) == 1
    assert len(engine.list_proposals(status="proposed")) == 1


def test_get_history(engine: MutationProposalEngine) -> None:
    engine.propose(MutationType.ADDITIVE, "moduleA", "first")
    engine.propose(MutationType.SUBTRACTIVE, "moduleA", "second")
    engine.propose(MutationType.ADDITIVE, "moduleB", "other")
    history = engine.get_history("moduleA")
    assert len(history) == 2


def test_get_proposal_none(engine: MutationProposalEngine) -> None:
    assert engine.get_proposal("nonexistent") is None


def test_mutation_type_values() -> None:
    assert MutationType.ADDITIVE.value == "additive"
    assert MutationType.STRUCTURAL.value == "structural"
