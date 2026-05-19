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
# Test Voting Framework ≡ Test
# 内涵 ≝ {Test, Voting, Framework}
# 外延 ≝ {e | e ∈ D-Governance ∧ implements(e, TestVotingFramework)}
# 功能 ⊢ {Test_Voting, Voting_Framework, Framework_Init}
# =============================================================================


# ---
# domain: D-Governance
# layer: test
# status: active
# ---

import pytest

pytestmark = pytest.mark.skip(reason="Module not yet implemented (M4)")



from organs.D_Governance.organs.voting_framework import (
    VoteType,
    VotingFramework,
)


@pytest.fixture
def fw() -> VotingFramework:
    return VotingFramework()


def test_create_ballot(fw: VotingFramework) -> None:
    ballot = fw.create_ballot("Vote X", ["yes", "no"], VoteType.SIMPLE_MAJORITY)
    assert ballot.ballot_id.startswith("BALLOT-")
    assert ballot.options == ["yes", "no"]
    assert not ballot.closed


def test_create_ballot_too_few_options(fw: VotingFramework) -> None:
    with pytest.raises(ValueError, match="at least 2"):
        fw.create_ballot("X", ["only"], VoteType.SIMPLE_MAJORITY)


def test_cast_vote(fw: VotingFramework) -> None:
    b = fw.create_ballot("X", ["a", "b"], VoteType.SIMPLE_MAJORITY)
    fw.cast_vote(b.ballot_id, "alice", "a")
    results = fw.get_results(b.ballot_id)
    assert results["a"] == 1.0


def test_cast_vote_invalid_option(fw: VotingFramework) -> None:
    b = fw.create_ballot("X", ["a", "b"], VoteType.SIMPLE_MAJORITY)
    with pytest.raises(ValueError, match="Invalid option"):
        fw.cast_vote(b.ballot_id, "alice", "c")


def test_double_vote(fw: VotingFramework) -> None:
    b = fw.create_ballot("X", ["a", "b"], VoteType.SIMPLE_MAJORITY)
    fw.cast_vote(b.ballot_id, "alice", "a")
    with pytest.raises(ValueError, match="already voted"):
        fw.cast_vote(b.ballot_id, "alice", "b")


def test_simple_majority(fw: VotingFramework) -> None:
    b = fw.create_ballot("X", ["a", "b"], VoteType.SIMPLE_MAJORITY, min_voters=2)
    fw.cast_vote(b.ballot_id, "alice", "a")
    assert not fw.is_decided(b.ballot_id)
    fw.cast_vote(b.ballot_id, "bob", "a")
    assert fw.is_decided(b.ballot_id)
    assert fw.get_winner(b.ballot_id) == "a"


def test_super_majority(fw: VotingFramework) -> None:
    b = fw.create_ballot("X", ["a", "b"], VoteType.SUPER_MAJORITY, min_voters=3)
    fw.cast_vote(b.ballot_id, "alice", "a")
    fw.cast_vote(b.ballot_id, "bob", "a")
    fw.cast_vote(b.ballot_id, "carol", "b")
    assert fw.is_decided(b.ballot_id)
    assert fw.get_winner(b.ballot_id) == "a"


def test_super_majority_not_met(fw: VotingFramework) -> None:
    b = fw.create_ballot("X", ["a", "b"], VoteType.SUPER_MAJORITY, min_voters=2)
    fw.cast_vote(b.ballot_id, "alice", "a")
    fw.cast_vote(b.ballot_id, "bob", "b")
    assert not fw.is_decided(b.ballot_id)


def test_unanimous(fw: VotingFramework) -> None:
    b = fw.create_ballot("X", ["a", "b"], VoteType.UNANIMOUS, min_voters=3)
    fw.cast_vote(b.ballot_id, "alice", "a")
    fw.cast_vote(b.ballot_id, "bob", "a")
    assert not fw.is_decided(b.ballot_id)
    fw.cast_vote(b.ballot_id, "carol", "a")
    assert fw.is_decided(b.ballot_id)


def test_unanimous_fails(fw: VotingFramework) -> None:
    b = fw.create_ballot("X", ["a", "b"], VoteType.UNANIMOUS, min_voters=2)
    fw.cast_vote(b.ballot_id, "alice", "a")
    fw.cast_vote(b.ballot_id, "bob", "b")
    assert not fw.is_decided(b.ballot_id)


def test_weighted_vote(fw: VotingFramework) -> None:
    b = fw.create_ballot("X", ["a", "b"], VoteType.WEIGHTED, min_voters=2)
    fw.cast_vote(b.ballot_id, "alice", "a", weight=3.0)
    fw.cast_vote(b.ballot_id, "bob", "b", weight=1.0)
    assert fw.is_decided(b.ballot_id)
    assert fw.get_winner(b.ballot_id) == "a"
    results = fw.get_results(b.ballot_id)
    assert results["a"] == 3.0
    assert results["b"] == 1.0


def test_close_ballot(fw: VotingFramework) -> None:
    b = fw.create_ballot("X", ["a", "b"], VoteType.SIMPLE_MAJORITY)
    fw.cast_vote(b.ballot_id, "alice", "a")
    result = fw.close_ballot(b.ballot_id)
    assert result["total_votes"] == 1
    assert b.closed


def test_vote_on_closed_ballot(fw: VotingFramework) -> None:
    b = fw.create_ballot("X", ["a", "b"], VoteType.SIMPLE_MAJORITY)
    fw.close_ballot(b.ballot_id)
    with pytest.raises(ValueError, match="closed"):
        fw.cast_vote(b.ballot_id, "alice", "a")


def test_list_ballots(fw: VotingFramework) -> None:
    fw.create_ballot("A", ["a", "b"], VoteType.SIMPLE_MAJORITY)
    b2 = fw.create_ballot("B", ["a", "b"], VoteType.SIMPLE_MAJORITY)
    fw.close_ballot(b2.ballot_id)
    assert len(fw.list_ballots()) == 2
    assert len(fw.list_ballots(open_only=True)) == 1


def test_ballot_not_found(fw: VotingFramework) -> None:
    with pytest.raises(KeyError):
        fw.get_results("nonexistent")


def test_get_winner_undecided(fw: VotingFramework) -> None:
    b = fw.create_ballot("X", ["a", "b"], VoteType.SIMPLE_MAJORITY, min_voters=3)
    fw.cast_vote(b.ballot_id, "alice", "a")
    assert fw.get_winner(b.ballot_id) is None
