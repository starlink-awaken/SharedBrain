from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Copilot"
Layer: tests/unit
Summary: SwarmOptimizer unit tests — topology optimization, detection strategies, evaluation.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Swarm Optimizer ≡ Test
# 内涵 ≝ {Test, Swarm, Optimizer}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestSwarmOptimizer)}
# 功能 ⊢ {Test_Swarm, Swarm_Optimizer, Optimizer_Init}
# =============================================================================



import time

import pytest

from organs.D_Execution.organs.engine.swarm_optimizer import (
    OptimizationAction,
    SwarmOptimizer,
    SwarmTopology,
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _balanced_topology() -> SwarmTopology:
    """Three nodes with equal load across one cluster."""
    return SwarmTopology(
        nodes={
            "n1": {"role": "general", "load": 0.5, "capabilities": {}, "cluster": "c1"},
            "n2": {"role": "general", "load": 0.5, "capabilities": {}, "cluster": "c1"},
            "n3": {"role": "general", "load": 0.5, "capabilities": {}, "cluster": "c1"},
        },
        clusters={"c1": ["n1", "n2", "n3"]},
        connections=[("n1", "n2"), ("n2", "n3")],
    )


def _imbalanced_topology() -> SwarmTopology:
    """One heavily loaded node, two idle ones."""
    return SwarmTopology(
        nodes={
            "n1": {"role": "general", "load": 0.9, "capabilities": {}, "cluster": "c1"},
            "n2": {"role": "general", "load": 0.1, "capabilities": {}, "cluster": "c1"},
            "n3": {"role": "general", "load": 0.1, "capabilities": {}, "cluster": "c1"},
        },
        clusters={"c1": ["n1", "n2", "n3"]},
        connections=[("n1", "n2")],
    )


# ---------------------------------------------------------------------------
# Tests — Dataclass basics
# ---------------------------------------------------------------------------


class TestDataclasses:
    def test_optimization_action_defaults(self) -> None:
        a = OptimizationAction(
            action_id="x",
            action_type="rebalance",
            target_nodes=["n1"],
            parameters={},
            reason="test",
            confidence=0.8,
        )
        assert a.applied is False
        assert a.result is None

    def test_swarm_topology_timestamp(self) -> None:
        before = time.time()
        t = SwarmTopology(nodes={}, clusters={}, connections=[])
        assert t.timestamp >= before


# ---------------------------------------------------------------------------
# Tests — detect_imbalance
# ---------------------------------------------------------------------------


class TestDetectImbalance:
    def test_balanced_returns_none(self) -> None:
        opt = SwarmOptimizer()
        assert opt.detect_imbalance(_balanced_topology()) is None

    def test_imbalanced_returns_action(self) -> None:
        opt = SwarmOptimizer()
        action = opt.detect_imbalance(_imbalanced_topology())
        assert action is not None
        assert action.action_type == "rebalance"
        assert set(action.target_nodes) == {"n1", "n2", "n3"}

    def test_single_node_returns_none(self) -> None:
        opt = SwarmOptimizer()
        topo = SwarmTopology(
            nodes={"n1": {"load": 0.9}},
            clusters={},
            connections=[],
        )
        assert opt.detect_imbalance(topo) is None


# ---------------------------------------------------------------------------
# Tests — detect_specialization
# ---------------------------------------------------------------------------


class TestDetectSpecialization:
    def test_high_capability_triggers_specialize(self) -> None:
        opt = SwarmOptimizer()
        topo = SwarmTopology(
            nodes={
                "n1": {
                    "role": "general",
                    "load": 0.5,
                    "capabilities": {"coding": 0.95, "math": 0.4},
                },
            },
            clusters={},
            connections=[],
        )
        actions = opt.detect_specialization(topo)
        assert len(actions) == 1
        assert actions[0].action_type == "specialize"
        assert actions[0].parameters["role"] == "coding"

    def test_low_capability_skipped(self) -> None:
        opt = SwarmOptimizer()
        topo = SwarmTopology(
            nodes={"n1": {"role": "general", "load": 0.5, "capabilities": {"coding": 0.5}}},
            clusters={},
            connections=[],
        )
        assert opt.detect_specialization(topo) == []

    def test_already_specialized_skipped(self) -> None:
        opt = SwarmOptimizer()
        topo = SwarmTopology(
            nodes={"n1": {"role": "coder", "load": 0.5, "capabilities": {"coding": 0.99}}},
            clusters={},
            connections=[],
        )
        assert opt.detect_specialization(topo) == []


# ---------------------------------------------------------------------------
# Tests — merge & split detection
# ---------------------------------------------------------------------------


class TestMergeSplit:
    def test_merge_underutilized_clusters(self) -> None:
        opt = SwarmOptimizer()
        topo = SwarmTopology(
            nodes={
                "n1": {"load": 0.1, "cluster": "c1"},
                "n2": {"load": 0.1, "cluster": "c2"},
            },
            clusters={"c1": ["n1"], "c2": ["n2"]},
            connections=[],
        )
        actions = opt.detect_merge_candidates(topo)
        assert len(actions) == 1
        assert actions[0].action_type == "merge"

    def test_split_overloaded_cluster(self) -> None:
        opt = SwarmOptimizer()
        topo = SwarmTopology(
            nodes={
                "n1": {"load": 0.95, "cluster": "c1"},
                "n2": {"load": 0.95, "cluster": "c1"},
            },
            clusters={"c1": ["n1", "n2"]},
            connections=[],
        )
        actions = opt.detect_split_candidates(topo)
        assert len(actions) == 1
        assert actions[0].action_type == "split"
        assert "new_cluster_id" in actions[0].parameters


# ---------------------------------------------------------------------------
# Tests — apply_action
# ---------------------------------------------------------------------------


class TestApplyAction:
    def test_apply_rebalance(self) -> None:
        opt = SwarmOptimizer()
        topo = _imbalanced_topology()
        action = opt.detect_imbalance(topo)
        assert action is not None
        new_topo = opt.apply_action(topo, action)
        loads = [new_topo.nodes[n]["load"] for n in new_topo.nodes]
        assert all(abs(x - loads[0]) < 1e-9 for x in loads)
        assert action.applied is True

    def test_apply_specialize(self) -> None:
        opt = SwarmOptimizer()
        action = OptimizationAction(
            action_id="sp1",
            action_type="specialize",
            target_nodes=["n1"],
            parameters={"role": "analyst"},
            reason="test",
            confidence=0.9,
        )
        topo = _balanced_topology()
        new_topo = opt.apply_action(topo, action)
        assert new_topo.nodes["n1"]["role"] == "analyst"
        # Original unchanged
        assert topo.nodes["n1"]["role"] == "general"

    def test_apply_split(self) -> None:
        opt = SwarmOptimizer()
        topo = SwarmTopology(
            nodes={
                "n1": {"load": 0.95, "cluster": "c1"},
                "n2": {"load": 0.95, "cluster": "c1"},
                "n3": {"load": 0.95, "cluster": "c1"},
                "n4": {"load": 0.95, "cluster": "c1"},
            },
            clusters={"c1": ["n1", "n2", "n3", "n4"]},
            connections=[],
        )
        action = OptimizationAction(
            action_id="sp2",
            action_type="split",
            target_nodes=["c1"],
            parameters={"new_cluster_id": "c1_split"},
            reason="overloaded",
            confidence=0.9,
        )
        new_topo = opt.apply_action(topo, action)
        assert "c1" in new_topo.clusters
        assert "c1_split" in new_topo.clusters
        assert len(new_topo.clusters["c1"]) + len(new_topo.clusters["c1_split"]) == 4

    def test_apply_migrate(self) -> None:
        opt = SwarmOptimizer()
        topo = _balanced_topology()
        action = OptimizationAction(
            action_id="mig1",
            action_type="migrate",
            target_nodes=["n1", "n2"],
            parameters={},
            reason="locality",
            confidence=0.6,
        )
        new_topo = opt.apply_action(topo, action)
        assert new_topo.nodes["n1"]["load"] == pytest.approx(0.4)
        assert new_topo.nodes["n2"]["load"] == pytest.approx(0.6)


# ---------------------------------------------------------------------------
# Tests — optimize (integration) & evaluation
# ---------------------------------------------------------------------------


class TestOptimizeIntegration:
    def test_optimize_returns_actions(self) -> None:
        opt = SwarmOptimizer()
        topo = _imbalanced_topology()
        actions = opt.optimize(topo)
        assert len(actions) >= 1
        assert any(a.action_type == "rebalance" for a in actions)

    def test_optimize_with_patterns(self) -> None:
        opt = SwarmOptimizer()
        topo = _balanced_topology()
        patterns = [
            {"type": "clustering", "source": "n1", "destination": "n3", "confidence": 0.7},
        ]
        actions = opt.optimize(topo, patterns=patterns)
        migrate_actions = [a for a in actions if a.action_type == "migrate"]
        assert len(migrate_actions) == 1

    def test_evaluate_balanced(self) -> None:
        opt = SwarmOptimizer()
        score = opt.evaluate_topology(_balanced_topology())
        assert score["balance_score"] > 0.9
        assert score["node_count"] == 3
        assert score["cluster_count"] == 1

    def test_evaluate_connectivity(self) -> None:
        opt = SwarmOptimizer()
        full = SwarmTopology(
            nodes={"a": {"load": 0.5}, "b": {"load": 0.5}, "c": {"load": 0.5}},
            clusters={},
            connections=[("a", "b"), ("b", "c"), ("a", "c")],
        )
        score = opt.evaluate_topology(full)
        assert score["connectivity"] == pytest.approx(1.0)

    def test_history_and_stats(self) -> None:
        opt = SwarmOptimizer()
        topo = _imbalanced_topology()
        opt.optimize(topo)
        assert len(opt.get_history()) >= 1
        stats = opt.get_stats()
        assert stats["total_optimizations"] == 1
        assert stats["actions_generated"] >= 1
