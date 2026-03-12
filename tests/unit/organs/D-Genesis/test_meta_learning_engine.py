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
# Test Meta Learning Engine ≡ Test
# 内涵 ≝ {Test, Meta, Learning, Engine}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, TestMetaLearningEngine)}
# 功能 ⊢ {Test_Meta, Meta_Learning, Learning_Init}
# =============================================================================

"""Unit tests for MetaLearningEngine."""

import os
import sys
import time
from pathlib import Path

import pytest

# ── path setup ────────────────────────────────────────────────────────────────
BOS_ROOT = Path(os.getcwd())
sys.path.insert(0, str(BOS_ROOT / "nucleus/Z-Microkernel/organs"))
sys.path.insert(0, str(BOS_ROOT / "organs/D-Genesis/organs"))

from meta_learning_engine import (  # noqa: E402
    MAMLLearner,
    MetaLearningEngine,
    MetaPolicy,
    MetaTask,
)

# ── helpers ───────────────────────────────────────────────────────────────────


def make_engine(tmp_path: Path) -> MetaLearningEngine:
    organs_dir = tmp_path / "organs"
    organs_dir.mkdir(exist_ok=True)
    (tmp_path / "data").mkdir(exist_ok=True)
    meta_path = str(organs_dir / "meta_learning_engine.py")
    Path(meta_path).touch()
    return MetaLearningEngine(metadata_path=meta_path)


def make_task(support_size: int = 3, query_size: int = 2) -> MetaTask:
    support = [{"x": float(i), "y": float(i * 2)} for i in range(support_size)]
    query = [{"x": float(i + 10), "y": float(i * 3)} for i in range(query_size)]
    return MetaTask(task_id=f"task_{time.time()}", support_set=support, query_set=query)


# ── fixtures ──────────────────────────────────────────────────────────────────


@pytest.fixture
def engine(tmp_path):
    return make_engine(tmp_path)


@pytest.fixture
def engine_with_policy(tmp_path):
    eng = make_engine(tmp_path)
    eng.register_meta_policy("policy1", input_dim=4, output_dim=2)
    return eng


# ── dataclass tests ───────────────────────────────────────────────────────────


class TestDataclasses:
    def test_meta_task_fields(self):
        task = MetaTask(task_id="t1", support_set=[{"x": 1}], query_set=[{"x": 2}])
        assert task.task_id == "t1"
        assert len(task.support_set) == 1

    def test_meta_policy_fields(self):
        policy = MetaPolicy(
            policy_id="p1",
            task_id="t1",
            parameters={"w": 0.5},
            adaptation_steps=5,
            inner_lr=0.01,
            outer_lr=0.001,
            performance=0.0,
            created_at=time.time(),
        )
        assert policy.policy_id == "p1"
        assert policy.inner_lr == 0.01


# ── MAMLLearner ───────────────────────────────────────────────────────────────


class TestMAMLLearner:
    def test_initialize_parameters(self):
        learner = MAMLLearner(
            policy_id="p1",
            input_dim=4,
            output_dim=2,
            meta_lr=0.01,
            inner_lr=0.1,
            inner_steps=3,
        )
        learner.initialize_parameters()
        assert "weights" in learner.meta_parameters
        assert learner.meta_parameters["weights"].shape == (4, 2)

    def test_inner_loop_returns_params(self):
        import numpy as np
        learner = MAMLLearner(
            policy_id="p1",
            input_dim=2,
            output_dim=1,
            meta_lr=0.01,
            inner_lr=0.1,
            inner_steps=2,
        )
        support = [
            {"features": np.array([1.0, 0.5]), "label": np.array([0.5])}
        ]
        adapted = learner.inner_loop(support)
        assert "weights" in adapted

    def test_outer_loop_returns_loss(self):
        import numpy as np
        learner = MAMLLearner(
            policy_id="p1",
            input_dim=2,
            output_dim=1,
            meta_lr=0.01,
            inner_lr=0.05,
            inner_steps=2,
        )
        # make_task creates dicts with x/y — build tasks with correct features/label keys
        def _make_np_task(support_size=2, query_size=2):
            support = [{"features": np.random.randn(2), "label": np.random.randn(1)}
                       for _ in range(support_size)]
            query = [{"features": np.random.randn(2), "label": np.random.randn(1)}
                     for _ in range(query_size)]
            import time
            return MetaTask(task_id=f"t_{time.time()}", support_set=support, query_set=query)

        tasks = [_make_np_task(2, 2) for _ in range(3)]
        loss = learner.outer_loop(tasks)
        assert isinstance(loss, float)
        assert loss >= 0.0


# ── engine init ───────────────────────────────────────────────────────────────


class TestInit:
    def test_engine_creates(self, engine):
        assert engine is not None

    def test_no_learners_initially(self, engine):
        assert engine.maml_learners == {}

    def test_no_policies_initially(self, engine):
        assert engine.meta_policies == {}

    def test_ping(self, engine):
        assert engine.ping() is True

    def test_zero_meta_trainings(self, engine):
        assert engine.total_meta_trainings == 0


# ── register_meta_policy ──────────────────────────────────────────────────────


class TestRegisterMetaPolicy:
    def test_policy_stored(self, engine):
        engine.register_meta_policy("p1", input_dim=4, output_dim=2)
        assert "p1" in engine.meta_policies

    def test_learner_stored(self, engine):
        engine.register_meta_policy("p1", input_dim=4, output_dim=2)
        assert "p1" in engine.maml_learners

    def test_policy_dimensions(self, engine):
        engine.register_meta_policy("p2", input_dim=8, output_dim=3, meta_lr=0.005)
        policy = engine.meta_policies["p2"]
        assert policy.inner_lr is not None

    def test_multiple_policies(self, engine):
        for i in range(3):
            engine.register_meta_policy(f"pol{i}", input_dim=2, output_dim=1)
        assert len(engine.meta_policies) == 3


# ── create_task / register_distribution ──────────────────────────────────────


class TestTaskDistribution:
    def test_create_task_returns_meta_task(self, engine):
        task = engine.create_task(
            support_set=[{"x": 1.0}],
            query_set=[{"x": 2.0}],
        )
        assert isinstance(task, MetaTask)
        assert task.task_id is not None

    def test_register_distribution_stores_tasks(self, engine):
        tasks = [make_task() for _ in range(3)]
        dist_id = engine.register_distribution("dist1", tasks)
        assert dist_id == "dist1"
        assert len(engine.task_distributions["dist1"]) == 3

    def test_add_tasks_extends_distribution(self, engine):
        tasks_a = [make_task()]
        engine.register_distribution("dist2", tasks_a)
        tasks_b = [make_task(), make_task()]
        engine.add_tasks("dist2", tasks_b)
        assert len(engine.task_distributions["dist2"]) == 3

    def test_add_tasks_creates_distribution_if_missing(self, engine):
        engine.add_tasks("new_dist", [make_task()])
        assert "new_dist" in engine.task_distributions


# ── get_policy / get_statistics ───────────────────────────────────────────────


class TestGetters:
    def test_get_policy_returns_none_unknown(self, engine):
        assert engine.get_policy("ghost") is None

    def test_get_policy_returns_policy(self, engine_with_policy):
        policy = engine_with_policy.get_policy("policy1")
        assert policy is not None
        assert policy.policy_id == "policy1"

    def test_get_statistics(self, engine_with_policy):
        stats = engine_with_policy.get_statistics()
        assert "total_meta_trainings" in stats
        assert "total_adaptations" in stats

    def test_stats_reflects_registered_policies(self, engine):
        engine.register_meta_policy("p1", 4, 2)
        engine.register_meta_policy("p2", 4, 2)
        stats = engine.get_statistics()
        assert stats["total_policies"] == 2


# ── meta_train ────────────────────────────────────────────────────────────────


class TestMetaTrain:
    def test_meta_train_unknown_policy_raises(self, engine):
        tasks = [make_task()]
        engine.register_distribution("d1", tasks)
        with pytest.raises(ValueError, match="not found"):
            engine.meta_train("ghost_policy", "d1", epochs=1)

    def test_meta_train_unknown_distribution_raises(self, engine_with_policy):
        with pytest.raises(ValueError, match="not found"):
            engine_with_policy.meta_train("policy1", "ghost_dist", epochs=1)

    def test_meta_train_returns_result(self, engine_with_policy):
        tasks = [make_task(support_size=3, query_size=2) for _ in range(4)]
        engine_with_policy.register_distribution("d1", tasks)
        result = engine_with_policy.meta_train("policy1", "d1", epochs=3, batch_size=2)
        assert isinstance(result, dict)
        assert "status" in result or "losses" in result


# ── adapt_to_new_task ─────────────────────────────────────────────────────────


class TestAdaptation:
    def test_adapt_unknown_policy_returns_none(self, engine):
        """Unknown policy → returns None (not raising)."""
        support = [{"features": [1.0, 0.5], "label": 1.0}]
        result = engine.adapt_to_new_task("ghost_policy", support)
        assert result is None

    def test_adapt_returns_params_dict(self, engine_with_policy):
        import numpy as np
        support = [{"features": np.array([float(i), float(i * 2), 0.0, 1.0]),
                    "label": np.array([0.5, 0.5])}
                   for i in range(3)]
        result = engine_with_policy.adapt_to_new_task("policy1", support)
        # Returns adapted params dict (numpy arrays)
        assert isinstance(result, dict)
        assert "weights" in result
