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
# Test Collective Mind ≡ Test
# 内涵 ≝ {Test, Collective, Mind}
# 外延 ≝ {e | e ∈ D-Governance ∧ implements(e, TestCollectiveMind)}
# 功能 ⊢ {Test_Collective, Collective_Mind, Mind_Init}
# =============================================================================

# ---
# domain: D-Governance
# layer: test
# status: active
# ---

import pytest

pytestmark = pytest.mark.skip(reason="Module not yet implemented (M4)")

from organs.D_Governance.organs.collective_mind import (
    ConsensusMode,
    EmergentIntelligence,
    FederatedLearning,
    MultiTwinDeliberation,
    VoteType,
)


def test_submit_proposal_rejects_non_participant() -> None:
    deliberation = MultiTwinDeliberation()
    session = deliberation.create_session(
        topic="family-memory-policy",
        participant_twin_ids=["twin-alpha", "twin-beta"],
    )

    accepted = deliberation.submit_proposal(
        session.session_id,
        "twin-gamma",
        "Outsider proposal should not land",
    )

    assert accepted is False
    assert deliberation.get_session(session.session_id) is not None
    assert deliberation.get_session(session.session_id).proposals == []


def test_vote_rejects_unknown_participants_and_unknown_proposals() -> None:
    deliberation = MultiTwinDeliberation()
    session = deliberation.create_session(
        topic="family-memory-policy",
        participant_twin_ids=["twin-alpha", "twin-beta"],
    )
    assert deliberation.submit_proposal(
        session.session_id,
        "twin-alpha",
        "Allow governed sharing",
    )
    proposal = deliberation.get_session(session.session_id).proposals[0]

    assert not deliberation.vote(
        session.session_id,
        "twin-gamma",
        proposal.proposal_id,
        VoteType.YES,
    )
    assert not deliberation.vote(
        session.session_id,
        "twin-beta",
        "proposal-missing",
        VoteType.YES,
    )
    assert deliberation.get_session(session.session_id).votes == []


def test_resolve_session_records_minority_position_for_rejected_decision() -> None:
    deliberation = MultiTwinDeliberation()
    session = deliberation.create_session(
        topic="family-memory-policy",
        participant_twin_ids=["twin-alpha", "twin-beta"],
    )
    assert deliberation.submit_proposal(
        session.session_id,
        "twin-alpha",
        "Require explicit family approval",
    )
    proposal = deliberation.get_session(session.session_id).proposals[0]
    assert deliberation.vote(
        session.session_id,
        "twin-beta",
        proposal.proposal_id,
        VoteType.NO,
    )

    outcome = deliberation.resolve_session(session.session_id)

    assert outcome is not None
    assert outcome.decision == "Rejected"
    assert "twin-beta" in outcome.minority_position
    assert "Require explicit family approval" in outcome.minority_position


def test_resolve_session_majority_uses_eligible_participants_not_submitted_weight() -> None:
    deliberation = MultiTwinDeliberation()
    session = deliberation.create_session(
        topic="family-memory-policy",
        participant_twin_ids=["twin-alpha", "twin-beta", "twin-gamma"],
        consensus_mode=ConsensusMode.MAJORITY,
    )
    assert deliberation.submit_proposal(
        session.session_id,
        "twin-alpha",
        "Require two-family approval",
    )
    proposal = deliberation.get_session(session.session_id).proposals[0]
    assert deliberation.vote(
        session.session_id,
        "twin-alpha",
        proposal.proposal_id,
        VoteType.YES,
        weight=99.0,
    )

    outcome = deliberation.resolve_session(session.session_id)

    assert outcome is not None
    assert outcome.decision == "Rejected"
    assert outcome.consensus_level == pytest.approx(0.3333, rel=1e-6)


def test_resolve_session_supermajority_uses_eligible_participants_not_submitted_weight() -> None:
    deliberation = MultiTwinDeliberation()
    session = deliberation.create_session(
        topic="family-memory-policy",
        participant_twin_ids=["twin-alpha", "twin-beta", "twin-gamma", "twin-delta"],
        consensus_mode=ConsensusMode.SUPERMAJORITY,
    )
    assert deliberation.submit_proposal(
        session.session_id,
        "twin-alpha",
        "Require broader approval",
    )
    proposal = deliberation.get_session(session.session_id).proposals[0]
    assert deliberation.vote(
        session.session_id,
        "twin-alpha",
        proposal.proposal_id,
        VoteType.YES,
        weight=10.0,
    )
    assert deliberation.vote(
        session.session_id,
        "twin-beta",
        proposal.proposal_id,
        VoteType.YES,
        weight=10.0,
    )

    outcome = deliberation.resolve_session(session.session_id)

    assert outcome is not None
    assert outcome.decision == "Rejected"
    assert outcome.consensus_level == pytest.approx(0.5, rel=1e-6)


def test_federated_learning_rejects_unknown_participants_and_aggregates_known_gradients() -> None:
    learning = FederatedLearning()
    round_state = learning.init_round(["family-alpha", "family-beta"])

    assert learning.submit_gradient(round_state.round_id, "family-alpha", [0.1] * 10)
    assert not learning.submit_gradient(round_state.round_id, "family-gamma", [0.2] * 10)

    status_before = learning.get_round_status(round_state.round_id)
    aggregation = learning.aggregate_gradients(round_state.round_id)
    status_after = learning.get_round_status(round_state.round_id)

    assert status_before["gradients_received"] == 1
    assert aggregation["num_participants"] == 1
    assert len(aggregation["aggregated"]) == 10
    assert status_after["aggregated"] is True


def test_submit_gradient_rejects_dimension_mismatch() -> None:
    learning = FederatedLearning()
    round_state = learning.init_round(["family-alpha"])

    with pytest.raises(ValueError, match="Gradient dimension 2 does not match expected 10"):
        learning.submit_gradient(round_state.round_id, "family-alpha", [0.1, 0.2])


def test_apply_aggregation_rejects_global_model_dimension_mismatch() -> None:
    learning = FederatedLearning()
    round_state = learning.init_round(["family-alpha"])
    assert learning.submit_gradient(round_state.round_id, "family-alpha", [0.1] * 10)

    with pytest.raises(ValueError, match="Global model dimension 3 does not match aggregated gradient dimension 10"):
        learning.apply_aggregation(round_state.round_id, [1.0, 2.0, 3.0])


def test_emergent_intelligence_promotes_high_confidence_patterns_and_recommends() -> None:
    intelligence = EmergentIntelligence()

    insights = intelligence.detect_insights(
        [
            {
                "name": "shared-memory trust uplift",
                "confidence": 0.82,
                "evidence": ["household approval rose", "handoff latency fell"],
            },
            {
                "name": "weak signal",
                "confidence": 0.2,
                "evidence": ["insufficient support"],
            },
        ]
    )
    recommendation = intelligence.generate_recommendation(insights)

    assert len(insights) == 1
    assert "shared-memory trust uplift" in insights[0].description
    assert "Primary signal" in recommendation
    assert "shared-memory trust uplift" in recommendation
    assert intelligence.evaluate_collective_wisdom("deliberation-1") == 0.75
