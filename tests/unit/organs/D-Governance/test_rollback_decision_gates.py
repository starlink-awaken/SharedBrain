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
# Test Rollback Decision Gates ≡ Test
# 内涵 ≝ {Test, Rollback, Decision, Gates}
# 外延 ≝ {e | e ∈ D-Governance ∧ implements(e, TestRollbackDecisionGates)}
# 功能 ⊢ {Test_Rollback, Rollback_Decision, Decision_Init}
# =============================================================================

# ---
# domain: D-Governance
# layer: test
# status: active
# ---

import pytest

from organs.D_Governance.organs.rollback_decision_gates import (
    RollbackDecision,
    RollbackDecisionGates,
    RollbackGate,
)


@pytest.fixture
def gates() -> RollbackDecisionGates:
    return RollbackDecisionGates()


def _make_gate(gid: str, name: str, threshold: float) -> RollbackGate:
    return RollbackGate(gate_id=gid, name=name, condition="metric >= threshold", threshold=threshold)


def test_register_and_get_gate(gates: RollbackDecisionGates) -> None:
    g = _make_gate("g1", "error_rate", 0.5)
    gates.register_gate(g)
    assert gates.get_gate("g1") is g


def test_get_gate_none(gates: RollbackDecisionGates) -> None:
    assert gates.get_gate("nonexistent") is None


def test_evaluate_gate_triggered(gates: RollbackDecisionGates) -> None:
    gates.register_gate(_make_gate("g1", "error_rate", 0.5))
    decision = gates.evaluate_gate("g1", 0.7)
    assert isinstance(decision, RollbackDecision)
    assert decision.triggered is True
    assert decision.metric_value == 0.7


def test_evaluate_gate_not_triggered(gates: RollbackDecisionGates) -> None:
    gates.register_gate(_make_gate("g1", "error_rate", 0.5))
    decision = gates.evaluate_gate("g1", 0.3)
    assert decision.triggered is False


def test_evaluate_gate_at_threshold(gates: RollbackDecisionGates) -> None:
    gates.register_gate(_make_gate("g1", "error_rate", 0.5))
    decision = gates.evaluate_gate("g1", 0.5)
    assert decision.triggered is True


def test_evaluate_gate_nonexistent_raises(gates: RollbackDecisionGates) -> None:
    with pytest.raises(KeyError):
        gates.evaluate_gate("nonexistent", 0.5)


def test_evaluate_all(gates: RollbackDecisionGates) -> None:
    gates.register_gate(_make_gate("g1", "error_rate", 0.5))
    gates.register_gate(_make_gate("g2", "latency", 100.0))
    decisions = gates.evaluate_all({"g1": 0.3, "g2": 150.0})
    assert len(decisions) == 2
    triggered = [d for d in decisions if d.triggered]
    assert len(triggered) == 1
    assert triggered[0].gate_id == "g2"


def test_should_rollback_true(gates: RollbackDecisionGates) -> None:
    gates.register_gate(_make_gate("g1", "error_rate", 0.5))
    assert gates.should_rollback({"g1": 0.8}) is True


def test_should_rollback_false(gates: RollbackDecisionGates) -> None:
    gates.register_gate(_make_gate("g1", "error_rate", 0.5))
    assert gates.should_rollback({"g1": 0.2}) is False


def test_list_gates(gates: RollbackDecisionGates) -> None:
    gates.register_gate(_make_gate("g1", "error_rate", 0.5))
    gates.register_gate(_make_gate("g2", "latency", 100.0))
    assert len(gates.list_gates()) == 2


def test_get_trigger_history(gates: RollbackDecisionGates) -> None:
    gates.register_gate(_make_gate("g1", "error_rate", 0.5))
    gates.evaluate_gate("g1", 0.3)
    gates.evaluate_gate("g1", 0.8)
    history = gates.get_trigger_history()
    assert len(history) == 2


def test_disable_gate(gates: RollbackDecisionGates) -> None:
    gates.register_gate(_make_gate("g1", "error_rate", 0.5))
    gates.disable_gate("g1")
    decision = gates.evaluate_gate("g1", 0.8)
    assert decision.triggered is False


def test_enable_gate(gates: RollbackDecisionGates) -> None:
    gates.register_gate(_make_gate("g1", "error_rate", 0.5))
    gates.disable_gate("g1")
    gates.enable_gate("g1")
    decision = gates.evaluate_gate("g1", 0.8)
    assert decision.triggered is True


def test_disable_nonexistent_raises(gates: RollbackDecisionGates) -> None:
    with pytest.raises(KeyError):
        gates.disable_gate("nonexistent")


def test_enable_nonexistent_raises(gates: RollbackDecisionGates) -> None:
    with pytest.raises(KeyError):
        gates.enable_gate("nonexistent")
