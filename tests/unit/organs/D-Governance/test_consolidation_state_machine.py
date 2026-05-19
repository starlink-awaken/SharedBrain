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
# Test Consolidation State Machine ≡ Test
# 内涵 ≝ {Test, Consolidation, State, Machine}
# 外延 ≝ {e | e ∈ D-Governance ∧ implements(e, TestConsolidationStateMachine)}
# 功能 ⊢ {Test_Consolidation, Consolidation_State, State_Init}
# =============================================================================

# ---
# domain: D-Governance
# layer: test
# status: active
# ---

import pytest

from organs.D_Governance.organs.consolidation_state_machine import (
    ConsolidationState,
    ConsolidationStateMachine,
)


@pytest.fixture
def sm() -> ConsolidationStateMachine:
    return ConsolidationStateMachine()


def test_create_item(sm: ConsolidationStateMachine) -> None:
    item = sm.create_item("Topic A")
    assert item.item_id.startswith("CONS-")
    assert item.title == "Topic A"
    assert item.state == ConsolidationState.GATHERING


def test_add_input(sm: ConsolidationStateMachine) -> None:
    item = sm.create_item("X")
    sm.add_input(item.item_id, {"source": "survey", "data": "result1"})
    fetched = sm.get_item(item.item_id)
    assert len(fetched.inputs) == 1


def test_add_input_wrong_state(sm: ConsolidationStateMachine) -> None:
    item = sm.create_item("X")
    sm.add_input(item.item_id, {"data": "a"})
    sm.advance(item.item_id)  # -> ANALYZING
    with pytest.raises(ValueError, match="GATHERING"):
        sm.add_input(item.item_id, {"data": "b"})


def test_advance_gathering_to_analyzing(sm: ConsolidationStateMachine) -> None:
    item = sm.create_item("X")
    sm.add_input(item.item_id, {"data": "input"})
    new_state = sm.advance(item.item_id)
    assert new_state == ConsolidationState.ANALYZING


def test_advance_gathering_no_inputs(sm: ConsolidationStateMachine) -> None:
    item = sm.create_item("X")
    with pytest.raises(ValueError, match="at least one input"):
        sm.advance(item.item_id)


def test_advance_through_analyzing(sm: ConsolidationStateMachine) -> None:
    item = sm.create_item("X")
    sm.add_input(item.item_id, {"data": "input"})
    sm.advance(item.item_id)  # -> ANALYZING
    new_state = sm.advance(item.item_id)  # -> PROPOSING
    assert new_state == ConsolidationState.PROPOSING


def test_set_proposal(sm: ConsolidationStateMachine) -> None:
    item = sm.create_item("X")
    sm.add_input(item.item_id, {"data": "input"})
    sm.advance(item.item_id)  # -> ANALYZING
    sm.advance(item.item_id)  # -> PROPOSING
    sm.set_proposal(item.item_id, {"summary": "Do Y"})
    fetched = sm.get_item(item.item_id)
    assert fetched.proposal == {"summary": "Do Y"}


def test_set_proposal_wrong_state(sm: ConsolidationStateMachine) -> None:
    item = sm.create_item("X")
    with pytest.raises(ValueError, match="PROPOSING"):
        sm.set_proposal(item.item_id, {"summary": "X"})


def test_advance_proposing_without_proposal(sm: ConsolidationStateMachine) -> None:
    item = sm.create_item("X")
    sm.add_input(item.item_id, {"data": "input"})
    sm.advance(item.item_id)  # -> ANALYZING
    sm.advance(item.item_id)  # -> PROPOSING
    with pytest.raises(ValueError, match="proposal"):
        sm.advance(item.item_id)


def test_set_decision(sm: ConsolidationStateMachine) -> None:
    item = sm.create_item("X")
    sm.add_input(item.item_id, {"data": "input"})
    sm.advance(item.item_id)  # -> ANALYZING
    sm.advance(item.item_id)  # -> PROPOSING
    sm.set_proposal(item.item_id, {"summary": "Do Y"})
    sm.advance(item.item_id)  # -> VOTING
    sm.set_decision(item.item_id, {"outcome": "approved"})
    fetched = sm.get_item(item.item_id)
    assert fetched.decision == {"outcome": "approved"}


def test_advance_voting_without_decision(sm: ConsolidationStateMachine) -> None:
    item = sm.create_item("X")
    sm.add_input(item.item_id, {"data": "input"})
    sm.advance(item.item_id)  # -> ANALYZING
    sm.advance(item.item_id)  # -> PROPOSING
    sm.set_proposal(item.item_id, {"summary": "Do Y"})
    sm.advance(item.item_id)  # -> VOTING
    with pytest.raises(ValueError, match="decision"):
        sm.advance(item.item_id)


def test_full_lifecycle(sm: ConsolidationStateMachine) -> None:
    item = sm.create_item("Full cycle")
    sm.add_input(item.item_id, {"data": "input"})
    sm.advance(item.item_id)  # -> ANALYZING
    sm.advance(item.item_id)  # -> PROPOSING
    sm.set_proposal(item.item_id, {"summary": "Do Y"})
    sm.advance(item.item_id)  # -> VOTING
    sm.set_decision(item.item_id, {"outcome": "approved"})
    sm.advance(item.item_id)  # -> DECIDED
    assert sm.get_state(item.item_id) == ConsolidationState.DECIDED


def test_archive(sm: ConsolidationStateMachine) -> None:
    item = sm.create_item("X")
    sm.add_input(item.item_id, {"data": "input"})
    sm.advance(item.item_id)  # -> ANALYZING
    sm.advance(item.item_id)  # -> PROPOSING
    sm.set_proposal(item.item_id, {"summary": "Do Y"})
    sm.advance(item.item_id)  # -> VOTING
    sm.set_decision(item.item_id, {"outcome": "approved"})
    sm.advance(item.item_id)  # -> DECIDED
    sm.archive(item.item_id)
    assert sm.get_state(item.item_id) == ConsolidationState.ARCHIVED


def test_archive_wrong_state(sm: ConsolidationStateMachine) -> None:
    item = sm.create_item("X")
    with pytest.raises(ValueError, match="DECIDED"):
        sm.archive(item.item_id)


def test_cannot_advance_past_decided(sm: ConsolidationStateMachine) -> None:
    item = sm.create_item("X")
    sm.add_input(item.item_id, {"data": "input"})
    sm.advance(item.item_id)
    sm.advance(item.item_id)
    sm.set_proposal(item.item_id, {"summary": "Do Y"})
    sm.advance(item.item_id)
    sm.set_decision(item.item_id, {"outcome": "approved"})
    sm.advance(item.item_id)  # -> DECIDED
    with pytest.raises(ValueError, match="archive"):
        sm.advance(item.item_id)


def test_list_items(sm: ConsolidationStateMachine) -> None:
    sm.create_item("A")
    item_b = sm.create_item("B")
    sm.add_input(item_b.item_id, {"data": "x"})
    sm.advance(item_b.item_id)
    assert len(sm.list_items()) == 2
    assert len(sm.list_items(ConsolidationState.GATHERING)) == 1
    assert len(sm.list_items(ConsolidationState.ANALYZING)) == 1


def test_get_item_not_found(sm: ConsolidationStateMachine) -> None:
    assert sm.get_item("nonexistent") is None


def test_get_state_not_found(sm: ConsolidationStateMachine) -> None:
    with pytest.raises(KeyError):
        sm.get_state("nonexistent")
