"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Exploration Engine ≡ Test
# 内涵 ≝ {Test, Exploration, Engine}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, TestExplorationEngine)}
# 功能 ⊢ {Test_Exploration, Exploration_Engine, Engine_Init}
# =============================================================================

"""Unit tests for ExplorationEngine."""

import os
import sys
from pathlib import Path

import pytest

# ── path setup ────────────────────────────────────────────────────────────────
BOS_ROOT = Path(os.getcwd())
sys.path.insert(0, str(BOS_ROOT / "nucleus/Z-Microkernel/organs"))
sys.path.insert(0, str(BOS_ROOT / "organs/D-Genesis/organs"))

from exploration_engine import ExplorationArm, ExplorationEngine  # noqa: E402

# ── helpers ───────────────────────────────────────────────────────────────────


def make_engine(tmp_path: Path, strategy: str = "ucb") -> ExplorationEngine:
    organs_dir = tmp_path / "organs"
    organs_dir.mkdir(exist_ok=True)
    (tmp_path / "data").mkdir(exist_ok=True)
    meta_path = str(organs_dir / "exploration_engine.py")
    Path(meta_path).touch()
    eng = ExplorationEngine(metadata_path=meta_path)
    eng.strategy = strategy
    return eng


# ── fixtures ──────────────────────────────────────────────────────────────────


@pytest.fixture
def engine(tmp_path):
    return make_engine(tmp_path)


@pytest.fixture
def engine_with_arms(tmp_path):
    eng = make_engine(tmp_path)
    eng.register_arm("arm_a", initial_value=0.0)
    eng.register_arm("arm_b", initial_value=0.0)
    eng.register_arm("arm_c", initial_value=0.0)
    return eng


# ── dataclass ─────────────────────────────────────────────────────────────────


class TestExplorationArm:
    def test_default_count_zero(self):
        arm = ExplorationArm(arm_id="test")
        assert arm.count == 0
        assert arm.reward_sum == 0.0

    def test_initial_value_stored(self):
        arm = ExplorationArm(arm_id="test", initial_value=0.5)
        assert arm.initial_value == 0.5


# ── init ──────────────────────────────────────────────────────────────────────


class TestInit:
    def test_default_strategy_ucb(self, engine):
        assert engine.strategy == "ucb"

    def test_no_arms_initially(self, engine):
        assert engine.arms == {}

    def test_total_pulls_zero(self, engine):
        assert engine.total_pulls == 0

    def test_ping(self, engine):
        assert engine.ping() is True


# ── arm registration ──────────────────────────────────────────────────────────


class TestRegisterArm:
    def test_register_single_arm(self, engine):
        engine.register_arm("arm1")
        assert "arm1" in engine.arms

    def test_register_with_initial_value(self, engine):
        engine.register_arm("arm1", initial_value=0.8)
        assert engine.arms["arm1"].initial_value == 0.8

    def test_register_multiple_arms(self, engine):
        for i in range(5):
            engine.register_arm(f"arm{i}")
        assert len(engine.arms) == 5


# ── UCB action selection ──────────────────────────────────────────────────────


class TestUCBSelection:
    def test_ucb_selects_unexplored_first(self, engine_with_arms):
        """UCB always picks unexplored arms first."""
        engine_with_arms.strategy = "ucb"
        # Manually simulate one arm having been pulled
        engine_with_arms.arms["arm_a"].count = 10
        engine_with_arms.arms["arm_a"].reward_sum = 8.0
        engine_with_arms.total_pulls = 10
        # arm_b and arm_c still unexplored → should select one of them
        action = engine_with_arms.select_action_ucb(["arm_a", "arm_b", "arm_c"])
        assert action in ["arm_b", "arm_c"]

    def test_ucb_empty_arms_returns_none(self, engine):
        result = engine.select_action_ucb([])
        assert result is None

    def test_ucb_single_arm(self, engine):
        engine.register_arm("only")
        result = engine.select_action_ucb(["only"])
        assert result == "only"

    def test_ucb_exploit_after_exploration(self, engine_with_arms):
        """After all arms explored, UCB should still return a valid arm."""
        engine_with_arms.total_pulls = 30
        for _name, arm in engine_with_arms.arms.items():
            arm.count = 10
            arm.reward_sum = 5.0
        result = engine_with_arms.select_action_ucb(list(engine_with_arms.arms.keys()))
        assert result in engine_with_arms.arms


# ── Thompson Sampling ─────────────────────────────────────────────────────────


class TestThompsonSampling:
    def test_thompson_empty_returns_none(self, engine):
        result = engine.select_action_thompson([])
        assert result is None

    def test_thompson_returns_valid_arm(self, engine_with_arms):
        arms = list(engine_with_arms.arms.keys())
        result = engine_with_arms.select_action_thompson(arms)
        assert result in engine_with_arms.arms


# ── Epsilon-Greedy ────────────────────────────────────────────────────────────


class TestEpsilonGreedy:
    def test_epsilon_greedy_empty_returns_none(self, engine):
        result = engine.select_action_epsilon_greedy([])
        assert result is None

    def test_epsilon_one_always_random(self, engine_with_arms):
        arms = list(engine_with_arms.arms.keys())
        result = engine_with_arms.select_action_epsilon_greedy(arms, epsilon=1.0)
        assert result in engine_with_arms.arms

    def test_epsilon_zero_exploits(self, engine_with_arms):
        """epsilon=0 → pure exploitation; choose best arm."""
        engine_with_arms.arms["arm_a"].count = 5
        engine_with_arms.arms["arm_a"].reward_sum = 10.0  # avg 2.0
        engine_with_arms.arms["arm_b"].count = 5
        engine_with_arms.arms["arm_b"].reward_sum = 2.0   # avg 0.4
        engine_with_arms.arms["arm_c"].count = 5
        engine_with_arms.arms["arm_c"].reward_sum = 1.0   # avg 0.2
        result = engine_with_arms.select_action_epsilon_greedy(
            ["arm_a", "arm_b", "arm_c"], epsilon=0.0
        )
        assert result == "arm_a"


# ── reward updates ────────────────────────────────────────────────────────────


class TestUpdateReward:
    def test_update_increments_count(self, engine_with_arms):
        engine_with_arms.update_reward("arm_a", 1.0)
        assert engine_with_arms.arms["arm_a"].count == 1

    def test_update_accumulates_reward(self, engine_with_arms):
        engine_with_arms.update_reward("arm_a", 2.0)
        engine_with_arms.update_reward("arm_a", 3.0)
        assert engine_with_arms.arms["arm_a"].reward_sum == pytest.approx(5.0)

    def test_update_increments_total_pulls(self, engine_with_arms):
        engine_with_arms.update_reward("arm_a", 1.0)
        assert engine_with_arms.total_pulls == 1

    def test_update_unknown_arm_does_not_crash(self, engine):
        """Unknown arm should be handled gracefully."""
        engine.update_reward("ghost_arm", 1.0)  # should not raise


# ── statistics & strategy switch ─────────────────────────────────────────────


class TestStatisticsAndConfig:
    def test_get_all_stats_returns_dict(self, engine_with_arms):
        stats = engine_with_arms.get_all_stats()
        assert isinstance(stats, dict)
        assert "total_pulls" in stats

    def test_get_arm_stats_known_arm(self, engine_with_arms):
        stats = engine_with_arms.get_arm_stats("arm_a")
        assert stats is not None
        assert "count" in stats

    def test_get_arm_stats_unknown_arm_returns_none(self, engine):
        assert engine.get_arm_stats("ghost") is None

    def test_set_strategy(self, engine):
        engine.set_strategy("thompson")
        assert engine.strategy == "thompson"

    def test_set_parameters_epsilon(self, engine):
        engine.set_parameters(epsilon=0.5)
        assert engine.epsilon == 0.5

    def test_set_parameters_ucb_c(self, engine):
        engine.set_parameters(ucb_c=3.0)
        assert engine.ucb_c == 3.0


# ── select_action (default strategy) ─────────────────────────────────────────


class TestSelectActionDefault:
    def test_select_action_no_arms_returns_none(self, engine):
        result = engine.select_action()
        assert result is None

    def test_select_action_returns_registered_arm(self, engine_with_arms):
        result = engine_with_arms.select_action()
        assert result in engine_with_arms.arms

    def test_select_action_epsilon_strategy(self, engine_with_arms):
        engine_with_arms.strategy = "epsilon_greedy"
        result = engine_with_arms.select_action()
        assert result in engine_with_arms.arms

    def test_select_action_thompson_strategy(self, engine_with_arms):
        engine_with_arms.strategy = "thompson"
        result = engine_with_arms.select_action()
        assert result in engine_with_arms.arms

    def test_reset_clears_arms(self, engine_with_arms):
        engine_with_arms.reset()
        # reset() resets counts and rewards but keeps arm registrations
        for arm in engine_with_arms.arms.values():
            assert arm.count == 0
            assert arm.reward_sum == 0.0
        assert engine_with_arms.total_pulls == 0
