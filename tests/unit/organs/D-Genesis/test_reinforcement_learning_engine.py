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
# Test Reinforcement Learning Engine ≡ Test
# 内涵 ≝ {Test, Reinforcement, Learning, Engine}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, TestReinforcementLearningEngine)}
# 功能 ⊢ {Test_Reinforcement, Reinforcement_Learning, Learning_Init}
# =============================================================================

"""Unit tests for ReinforcementLearningEngine."""

import os
import sys
import time
from pathlib import Path

import pytest

# ── path setup ────────────────────────────────────────────────────────────────
BOS_ROOT = Path(os.getcwd())
sys.path.insert(0, str(BOS_ROOT / "nucleus/Z-Microkernel/organs"))
sys.path.insert(0, str(BOS_ROOT / "organs/D-Genesis/organs"))

from reinforcement_learning_engine import (  # noqa: E402
    Policy,
    ReinforcementLearningEngine,
    RLTask,
    Transition,
)

# ── helpers ───────────────────────────────────────────────────────────────────


def make_engine(tmp_path: Path) -> ReinforcementLearningEngine:
    """Create an engine backed by a temp directory."""
    organs_dir = tmp_path / "organs"
    organs_dir.mkdir(exist_ok=True)
    (tmp_path / "data").mkdir(exist_ok=True)
    meta_path = str(organs_dir / "reinforcement_learning_engine.py")
    Path(meta_path).touch()
    return ReinforcementLearningEngine(metadata_path=meta_path)


# ── fixtures ──────────────────────────────────────────────────────────────────


@pytest.fixture
def engine(tmp_path):
    return make_engine(tmp_path)


@pytest.fixture
def engine_with_task(tmp_path):
    eng = make_engine(tmp_path)
    eng.register_task(
        task_id="task1",
        state_space=["health", "energy"],
        action_space=["attack", "defend", "flee"],
        learning_rate=0.1,
        discount_factor=0.9,
        epsilon=0.0,  # no exploration – always exploit
        algorithm="q_learning",
    )
    return eng


@pytest.fixture
def engine_pg(tmp_path):
    eng = make_engine(tmp_path)
    eng.register_task(
        task_id="pg_task",
        state_space=["x", "y"],
        action_space=["left", "right", "up"],
        learning_rate=0.05,
        discount_factor=0.95,
        epsilon=0.1,
        algorithm="policy_gradient",
    )
    return eng


# ── dataclass tests ───────────────────────────────────────────────────────────


class TestDataclasses:
    def test_transition_fields(self):
        t = Transition(
            state={"s": 1},
            action="go",
            reward=1.0,
            next_state={"s": 2},
            done=False,
            timestamp=time.time(),
        )
        assert t.reward == 1.0
        assert not t.done

    def test_rl_task_default_algorithm(self):
        task = RLTask(
            task_id="t",
            state_space=["s"],
            action_space=["a"],
            learning_rate=0.1,
            discount_factor=0.9,
            epsilon=0.1,
            created_at=time.time(),
        )
        assert task.algorithm == "q_learning"

    def test_policy_fields(self):
        import numpy as np

        p = Policy(
            task_id="t",
            policy_params={"weights": np.zeros(3)},
            baseline=0.0,
            created_at=time.time(),
        )
        assert p.task_id == "t"


# ── engine initialisation ─────────────────────────────────────────────────────


class TestInit:
    def test_engine_creates_successfully(self, engine):
        assert engine is not None

    def test_default_batch_size(self, engine):
        assert engine.batch_size == 10

    def test_empty_tasks_on_start(self, engine):
        assert engine.tasks == {}

    def test_empty_replay_buffer(self, engine):
        assert engine.replay_buffer == []

    def test_ping(self, engine):
        assert engine.ping() is True


# ── task registration ─────────────────────────────────────────────────────────


class TestRegisterTask:
    def test_register_q_learning_task(self, engine):
        engine.register_task("t1", ["s1", "s2"], ["a1", "a2"])
        assert "t1" in engine.tasks

    def test_task_properties_stored(self, engine):
        engine.register_task("t1", ["s1"], ["a1", "a2"], learning_rate=0.2)
        task = engine.tasks["t1"]
        assert task.learning_rate == 0.2
        assert task.action_space == ["a1", "a2"]

    def test_register_policy_gradient_task(self, engine):
        engine.register_task("pg1", ["x"], ["left", "right"], algorithm="policy_gradient")
        assert "pg1" in engine.tasks
        assert "pg1" in engine.policies

    def test_q_table_initialized_on_register(self, engine):
        engine.register_task("t2", ["s"], ["a"])
        assert "t2" in engine.q_tables

    def test_multiple_task_registration(self, engine):
        for i in range(3):
            engine.register_task(f"task{i}", ["s"], ["a"])
        assert len(engine.tasks) == 3


# ── action selection ──────────────────────────────────────────────────────────


class TestSelectAction:
    def test_select_action_returns_valid_action(self, engine_with_task):
        action = engine_with_task.select_action("task1", {"health": 1.0, "energy": 0.5})
        assert action in ["attack", "defend", "flee"]

    def test_select_action_unknown_task_raises(self, engine):
        with pytest.raises(ValueError, match="not found"):
            engine.select_action("nonexistent", {})

    def test_select_action_policy_gradient(self, engine_pg):
        action = engine_pg.select_action("pg_task", {"x": 0.5, "y": 0.3})
        assert action in ["left", "right", "up"]

    def test_epsilon_one_always_random(self, tmp_path):
        """epsilon=1.0 → pure exploration, still returns valid action."""
        eng = make_engine(tmp_path)
        eng.register_task("et", ["s"], ["a1", "a2"], epsilon=1.0)
        action = eng.select_action("et", {"s": 0.0})
        assert action in ["a1", "a2"]


# ── experience & training ─────────────────────────────────────────────────────


class TestExperienceAndTraining:
    def test_add_experience_grows_buffer(self, engine_with_task):
        engine_with_task.add_experience("task1", {"health": 1}, "attack", 1.0, {"health": 0.9}, False)
        assert len(engine_with_task.replay_buffer) == 1

    def test_add_experience_increments_total(self, engine_with_task):
        for _ in range(3):
            engine_with_task.add_experience("task1", {"health": 1}, "attack", 1.0, {"health": 0.9}, False)
        assert engine_with_task.total_experiences == 3

    def test_train_insufficient_data_returns_status(self, engine_with_task):
        # Buffer has 0 items → insufficient
        result = engine_with_task.train_from_buffer("task1")
        assert result["status"] == "insufficient_data"

    def test_train_q_learning_succeeds_with_enough_data(self, engine_with_task):
        """Fill buffer past batch_size and trigger training explicitly."""
        for i in range(15):
            engine_with_task.add_experience(
                "task1",
                {"health": float(i % 2), "energy": 1.0},
                "attack",
                float(i % 3),
                {"health": float((i + 1) % 2), "energy": 0.9},
                i == 14,
            )
        result = engine_with_task.train_from_buffer("task1")
        assert result["status"] == "success"
        assert "avg_loss" in result

    def test_train_increments_training_steps(self, engine_with_task):
        for _i in range(15):
            engine_with_task.add_experience(
                "task1", {"health": 1.0, "energy": 1.0}, "defend", 0.5,
                {"health": 0.9, "energy": 0.9}, False
            )
        engine_with_task.train_from_buffer("task1")
        assert engine_with_task.total_training_steps >= 1

    def test_train_unknown_task_skips_when_buffer_empty(self, engine):
        # Buffer is empty → returns insufficient_data before task lookup
        result = engine.train_from_buffer("ghost_task")
        assert result["status"] == "insufficient_data"

    def test_train_policy_gradient_succeeds(self, engine_pg):
        for i in range(15):
            engine_pg.add_experience(
                "pg_task",
                {"x": float(i % 3), "y": float(i % 2)},
                "left",
                float(i % 2),
                {"x": float((i + 1) % 3), "y": 0.0},
                False,
            )
        result = engine_pg.train_from_buffer("pg_task")
        assert result["status"] == "success"
        assert "baseline" in result


# ── get_policy / get_statistics ───────────────────────────────────────────────


class TestGetters:
    def test_get_policy_returns_none_unknown(self, engine):
        assert engine.get_policy("ghost") is None

    def test_get_statistics_structure(self, engine_with_task):
        stats = engine_with_task.get_statistics()
        assert "total_tasks" in stats
        assert "total_training_steps" in stats

    def test_get_statistics_counts_registered_tasks(self, engine):
        engine.register_task("t1", ["s"], ["a"])
        engine.register_task("t2", ["s"], ["a"])
        stats = engine.get_statistics()
        assert stats["total_tasks"] == 2
