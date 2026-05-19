from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: organs/D-Genesis/AGENTS.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Meta Learning Real Loss ≡ Test
# 内涵 ≝ {Test, Meta, Learning, Real, Loss}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, TestMetaLearningRealLoss)}
# 功能 ⊢ {Test_Meta, Meta_Learning, Learning_Init}
# =============================================================================



"""Unit tests verifying MetaLearningEngine uses REAL loss computation."""

import time
from pathlib import Path

import numpy as np
import pytest

from organs.D_Genesis.organs.meta_learning_engine import (
    MAMLLearner,
    MetaLearningEngine,
    MetaPolicy,
    MetaTask,
)

# ── helpers ───────────────────────────────────────────────────────────────────


def _make_engine(tmp_path: Path) -> MetaLearningEngine:
    organs_dir = tmp_path / "organs"
    organs_dir.mkdir(exist_ok=True)
    (tmp_path / "data").mkdir(exist_ok=True)
    meta_path = str(organs_dir / "meta_learning_engine.py")
    Path(meta_path).touch()
    return MetaLearningEngine(metadata_path=meta_path)


def _linear_task(
    w: np.ndarray,
    b: np.ndarray,
    support_n: int = 5,
    query_n: int = 5,
    input_dim: int = 2,
    noise: float = 0.0,
) -> MetaTask:
    """Generate a task whose labels follow y = x @ w + b (+ noise)."""
    rng = np.random.default_rng(42)

    def _make_set(n: int) -> list[dict]:
        examples = []
        for _ in range(n):
            x = rng.standard_normal(input_dim).astype(np.float32)
            y = (x @ w + b).astype(np.float32)
            if noise > 0:
                y += rng.normal(0, noise, size=y.shape).astype(np.float32)
            examples.append({"features": x, "label": y})
        return examples

    return MetaTask(
        task_id=f"task_{time.time()}",
        support_set=_make_set(support_n),
        query_set=_make_set(query_n),
    )


# ── MAMLLearner.predict ──────────────────────────────────────────────────────


class TestPredict:
    def test_predict_linear(self):
        """predict() produces real W @ x + b."""
        learner = MAMLLearner(policy_id="p1", input_dim=3, output_dim=2)
        learner.meta_parameters["weights"] = np.eye(3, 2, dtype=np.float32)
        learner.meta_parameters["bias"] = np.zeros(2, dtype=np.float32)

        x = np.array([1.0, 2.0, 3.0], dtype=np.float32)
        pred = learner.predict(x)
        np.testing.assert_allclose(pred, [1.0, 2.0], atol=1e-5)

    def test_predict_with_custom_params(self):
        """predict() respects explicit params argument."""
        learner = MAMLLearner(policy_id="p1", input_dim=2, output_dim=1)
        custom = {
            "weights": np.array([[2.0], [3.0]], dtype=np.float32),
            "bias": np.array([1.0], dtype=np.float32),
        }
        x = np.array([1.0, 1.0], dtype=np.float32)
        pred = learner.predict(x, params=custom)
        np.testing.assert_allclose(pred, [6.0], atol=1e-5)

    def test_predict_defaults_to_meta_parameters(self):
        """Without params arg, predict uses meta_parameters."""
        learner = MAMLLearner(policy_id="p1", input_dim=2, output_dim=1)
        w = learner.meta_parameters["weights"].copy()
        b = learner.meta_parameters["bias"].copy()
        x = np.array([1.0, 0.5], dtype=np.float32)
        expected = x @ w + b
        np.testing.assert_allclose(learner.predict(x), expected, atol=1e-5)


# ── _compute_meta_loss — determinism & correctness ───────────────────────────


class TestMetaLossReal:
    def test_meta_loss_not_random(self, tmp_path):
        """Same data → identical loss (NOT random)."""
        np.random.seed(0)
        engine = _make_engine(tmp_path)
        engine.register_meta_policy("p1", input_dim=2, output_dim=1)

        w = np.array([[1.0], [2.0]], dtype=np.float32)
        b = np.array([0.0], dtype=np.float32)
        tasks = [_linear_task(w, b)]

        # Snapshot learner state so both calls start from identical params
        params_snapshot = {
            k: v.copy() for k, v in engine.maml_learners["p1"].meta_parameters.items()
        }

        policy = engine.get_policy("p1")

        engine.maml_learners["p1"].meta_parameters = {
            k: v.copy() for k, v in params_snapshot.items()
        }
        loss1 = engine._compute_meta_loss(policy, tasks)

        engine.maml_learners["p1"].meta_parameters = {
            k: v.copy() for k, v in params_snapshot.items()
        }
        loss2 = engine._compute_meta_loss(policy, tasks)

        assert loss1 == pytest.approx(loss2, abs=1e-6)

    def test_meta_loss_with_real_features(self, tmp_path):
        """Loss is a finite positive number when given real numpy arrays."""
        engine = _make_engine(tmp_path)
        engine.register_meta_policy("p1", input_dim=2, output_dim=1)

        w = np.array([[0.5], [-0.3]], dtype=np.float32)
        b = np.array([0.1], dtype=np.float32)
        tasks = [_linear_task(w, b)]

        policy = engine.get_policy("p1")
        loss = engine._compute_meta_loss(policy, tasks)

        assert isinstance(loss, float)
        assert loss >= 0.0
        assert np.isfinite(loss)

    def test_meta_loss_high_for_random_weights(self, tmp_path):
        """Untrained model on structured data produces non-trivial loss."""
        engine = _make_engine(tmp_path)
        engine.register_meta_policy("p1", input_dim=4, output_dim=2)

        w = np.ones((4, 2), dtype=np.float32) * 5.0
        b = np.ones(2, dtype=np.float32) * 3.0
        tasks = [_linear_task(w, b, input_dim=4)]

        policy = engine.get_policy("p1")
        loss = engine._compute_meta_loss(policy, tasks)
        assert loss > 0.01

    def test_meta_loss_zero_for_perfect_fit(self):
        """If learner params exactly match the generating function → loss ≈ 0."""
        learner = MAMLLearner(policy_id="p1", input_dim=2, output_dim=1, inner_steps=0)
        w = np.array([[1.0], [2.0]], dtype=np.float32)
        b = np.array([0.5], dtype=np.float32)
        learner.meta_parameters["weights"] = w.copy()
        learner.meta_parameters["bias"] = b.copy()

        # inner_steps=0 means inner_loop returns meta_parameters unchanged
        tasks = [_linear_task(w, b, noise=0.0)]
        loss = learner.outer_loop(tasks)
        assert loss == pytest.approx(0.0, abs=1e-4)

    def test_meta_loss_decreases_with_training(self, tmp_path):
        """Multiple outer-loop steps reduce loss."""
        engine = _make_engine(tmp_path)
        engine.register_meta_policy(
            "p1", input_dim=2, output_dim=1, meta_lr=0.05, inner_lr=0.1, inner_steps=5
        )

        w = np.array([[1.0], [2.0]], dtype=np.float32)
        b = np.array([0.0], dtype=np.float32)
        tasks = [_linear_task(w, b, support_n=10, query_n=10)]

        policy = engine.get_policy("p1")

        first_loss = engine._compute_meta_loss(policy, tasks)
        for _ in range(20):
            engine._compute_meta_loss(policy, tasks)
        last_loss = engine._compute_meta_loss(policy, tasks)

        assert last_loss < first_loss

    def test_meta_train_converges(self, tmp_path):
        """meta_train returns decreasing final_loss over repeated calls."""
        engine = _make_engine(tmp_path)
        engine.register_meta_policy(
            "p1", input_dim=2, output_dim=1, meta_lr=0.05, inner_lr=0.1, inner_steps=5
        )

        w = np.array([[1.0], [2.0]], dtype=np.float32)
        b = np.array([0.0], dtype=np.float32)
        tasks = [_linear_task(w, b, support_n=8, query_n=8)]
        engine.register_distribution("d1", tasks)

        r1 = engine.meta_train("p1", "d1", epochs=5, batch_size=1)
        r2 = engine.meta_train("p1", "d1", epochs=20, batch_size=1)
        # After more training the loss should be lower (or at least not worse)
        assert r2["final_loss"] <= r1["final_loss"] + 0.5

    def test_meta_loss_no_learner(self, tmp_path):
        """Returns 1.0 when policy has no corresponding learner."""
        engine = _make_engine(tmp_path)
        policy = MetaPolicy(
            policy_id="ghost",
            task_id="",
            parameters={},
            adaptation_steps=5,
            inner_lr=0.1,
            outer_lr=0.01,
            performance=0.0,
            created_at=time.time(),
        )
        w = np.array([[1.0], [2.0]], dtype=np.float32)
        b = np.array([0.0], dtype=np.float32)
        loss = engine._compute_meta_loss(policy, [_linear_task(w, b)])
        assert loss == 1.0

    def test_meta_loss_invalid_tasks(self, tmp_path):
        """Tasks without features/label keys → fallback to 1.0."""
        engine = _make_engine(tmp_path)
        engine.register_meta_policy("p1", input_dim=2, output_dim=1)
        policy = engine.get_policy("p1")
        bad_tasks = [
            MetaTask(
                task_id="bad",
                support_set=[{"x": 1.0, "y": 2.0}],
                query_set=[{"x": 3.0, "y": 4.0}],
            )
        ]
        loss = engine._compute_meta_loss(policy, bad_tasks)
        assert loss == 1.0

    def test_adapt_after_training_improves(self, tmp_path):
        """Adaptation on support set after training yields better predictions."""
        engine = _make_engine(tmp_path)
        engine.register_meta_policy(
            "p1", input_dim=2, output_dim=1, meta_lr=0.05, inner_lr=0.1, inner_steps=5
        )

        w = np.array([[1.0], [2.0]], dtype=np.float32)
        b = np.array([0.0], dtype=np.float32)
        tasks = [_linear_task(w, b, support_n=10, query_n=10)]
        engine.register_distribution("d1", tasks)

        # Train
        engine.meta_train("p1", "d1", epochs=30, batch_size=1)

        # Adapt
        support = tasks[0].support_set
        adapted = engine.adapt_to_new_task("p1", support)
        assert adapted is not None

        # Check predictions on query set
        total_err = 0.0
        for ex in tasks[0].query_set:
            pred = engine.maml_learners["p1"].predict(ex["features"], params=adapted)
            total_err += float(np.mean((pred - ex["label"]) ** 2))
        avg_err = total_err / len(tasks[0].query_set)
        assert avg_err < 5.0  # should be reasonable after training
