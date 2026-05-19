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
# Test Mutation Registry ≡ Test
# 内涵 ≝ {Test, Mutation, Registry}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestMutationRegistry)}
# 功能 ⊢ {Test_Mutation, Mutation_Registry, Registry_Init}
# =============================================================================

# ---
# domain: Z-Genesis
# layer: test
# status: active
# ---
"""Tests for Z-Genesis MutationRegistry."""

import pytest

from nucleus.Z_Genesis.engine.mutation_registry import (
    MutationProposal,
    MutationRegistry,
    MutationStatus,
)


@pytest.fixture()
def registry() -> MutationRegistry:
    return MutationRegistry()


class TestPropose:
    def test_propose_creates_proposal(self, registry: MutationRegistry):
        p = registry.propose("router", "Improve routing latency")
        assert isinstance(p, MutationProposal)
        assert p.status == MutationStatus.PROPOSED
        assert p.target == "router"

    def test_propose_assigns_unique_ids(self, registry: MutationRegistry):
        ids = {registry.propose("x", f"d{i}").proposal_id for i in range(10)}
        assert len(ids) == 10

    def test_propose_with_metadata(self, registry: MutationRegistry):
        p = registry.propose("mem", "shrink", metadata={"priority": "high"})
        assert p.metadata["priority"] == "high"


class TestTransition:
    def test_proposed_to_under_review(self, registry: MutationRegistry):
        p = registry.propose("x", "d")
        result = registry.transition(p.proposal_id, MutationStatus.UNDER_REVIEW)
        assert result.status == MutationStatus.UNDER_REVIEW
        assert result.reviewed_at is not None

    def test_full_happy_path(self, registry: MutationRegistry):
        p = registry.propose("x", "d")
        registry.transition(p.proposal_id, MutationStatus.UNDER_REVIEW)
        registry.transition(p.proposal_id, MutationStatus.APPROVED)
        registry.transition(p.proposal_id, MutationStatus.APPLIED)
        assert p.status == MutationStatus.APPLIED
        assert p.applied_at is not None

    def test_reject_from_proposed(self, registry: MutationRegistry):
        p = registry.propose("x", "d")
        registry.transition(p.proposal_id, MutationStatus.REJECTED)
        assert p.status == MutationStatus.REJECTED

    def test_rollback_from_applied(self, registry: MutationRegistry):
        p = registry.propose("x", "d")
        registry.transition(p.proposal_id, MutationStatus.UNDER_REVIEW)
        registry.transition(p.proposal_id, MutationStatus.APPROVED)
        registry.transition(p.proposal_id, MutationStatus.APPLIED)
        registry.transition(p.proposal_id, MutationStatus.ROLLED_BACK)
        assert p.status == MutationStatus.ROLLED_BACK

    def test_invalid_transition_raises(self, registry: MutationRegistry):
        p = registry.propose("x", "d")
        with pytest.raises(ValueError, match="Cannot transition"):
            registry.transition(p.proposal_id, MutationStatus.APPLIED)

    def test_missing_proposal_raises(self, registry: MutationRegistry):
        with pytest.raises(KeyError, match="not found"):
            registry.transition("nonexistent", MutationStatus.APPROVED)


class TestGet:
    def test_get_existing(self, registry: MutationRegistry):
        p = registry.propose("x", "d")
        assert registry.get(p.proposal_id) is p

    def test_get_missing_returns_none(self, registry: MutationRegistry):
        assert registry.get("nope") is None


class TestListByStatus:
    def test_list_all(self, registry: MutationRegistry):
        for i in range(3):
            registry.propose("x", f"d{i}")
        assert len(registry.list_by_status()) == 3

    def test_list_filtered(self, registry: MutationRegistry):
        p1 = registry.propose("x", "d1")
        registry.propose("x", "d2")
        registry.transition(p1.proposal_id, MutationStatus.UNDER_REVIEW)
        assert len(registry.list_by_status(MutationStatus.UNDER_REVIEW)) == 1
        assert len(registry.list_by_status(MutationStatus.PROPOSED)) == 1


class TestGetStats:
    def test_empty_stats(self, registry: MutationRegistry):
        stats = registry.get_stats()
        assert all(v == 0 for v in stats.values())
        assert "proposed" in stats

    def test_stats_after_proposals(self, registry: MutationRegistry):
        registry.propose("a", "d1")
        p2 = registry.propose("b", "d2")
        registry.transition(p2.proposal_id, MutationStatus.REJECTED)
        stats = registry.get_stats()
        assert stats["proposed"] == 1
        assert stats["rejected"] == 1
