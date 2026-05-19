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
# Test Fitness Evaluator ≡ Test
# 内涵 ≝ {Test, Fitness, Evaluator}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestFitnessEvaluator)}
# 功能 ⊢ {Test_Fitness, Fitness_Evaluator, Evaluator_Init}
# =============================================================================

# ---
# domain: Z-Genesis
# layer: test
# status: active
# ---
"""Tests for Z-Genesis FitnessEvaluator."""

import pytest

from nucleus.Z_Genesis.engine.fitness_evaluator import (
    FitnessEvaluator,
    FitnessGrade,
)


@pytest.fixture()
def evaluator() -> FitnessEvaluator:
    return FitnessEvaluator()


class TestRegisterAndUpdate:
    def test_register_metric(self, evaluator: FitnessEvaluator):
        evaluator.register_metric("cpu", weight=2.0, threshold=0.5)
        report = evaluator.evaluate()
        assert len(report.metrics) == 1
        assert report.metrics[0].name == "cpu"
        assert report.metrics[0].weight == 2.0

    def test_update_metric_auto_registers(self, evaluator: FitnessEvaluator):
        evaluator.update_metric("latency", 0.8)
        report = evaluator.evaluate()
        assert len(report.metrics) == 1
        assert report.metrics[0].value == 0.8

    def test_update_clamps_value(self, evaluator: FitnessEvaluator):
        evaluator.update_metric("x", 1.5)
        evaluator.update_metric("y", -0.3)
        report = evaluator.evaluate()
        values = {m.name: m.value for m in report.metrics}
        assert values["x"] == 1.0
        assert values["y"] == 0.0


class TestEvaluate:
    def test_empty_returns_critical(self, evaluator: FitnessEvaluator):
        report = evaluator.evaluate()
        assert report.grade == FitnessGrade.CRITICAL
        assert report.overall_score == 0.0

    def test_single_metric_excellent(self, evaluator: FitnessEvaluator):
        evaluator.update_metric("perf", 0.95)
        report = evaluator.evaluate()
        assert report.grade == FitnessGrade.EXCELLENT
        assert report.overall_score == pytest.approx(0.95)

    def test_weighted_average(self, evaluator: FitnessEvaluator):
        evaluator.register_metric("a", weight=3.0)
        evaluator.register_metric("b", weight=1.0)
        evaluator.update_metric("a", 1.0)
        evaluator.update_metric("b", 0.0)
        report = evaluator.evaluate()
        assert report.overall_score == pytest.approx(0.75)

    def test_below_threshold_flagged(self, evaluator: FitnessEvaluator):
        evaluator.register_metric("x", threshold=0.8)
        evaluator.update_metric("x", 0.5)
        report = evaluator.evaluate()
        assert "x" in report.below_threshold


class TestGrades:
    @pytest.mark.parametrize(
        "score,expected",
        [
            (0.95, FitnessGrade.EXCELLENT),
            (0.9, FitnessGrade.EXCELLENT),
            (0.85, FitnessGrade.GOOD),
            (0.7, FitnessGrade.GOOD),
            (0.6, FitnessGrade.FAIR),
            (0.4, FitnessGrade.POOR),
            (0.3, FitnessGrade.POOR),
            (0.1, FitnessGrade.CRITICAL),
        ],
    )
    def test_grade_boundaries(
        self, evaluator: FitnessEvaluator, score: float, expected: FitnessGrade
    ):
        evaluator.update_metric("m", score)
        assert evaluator.evaluate().grade == expected


class TestShouldEvolve:
    def test_low_score_should_evolve(self, evaluator: FitnessEvaluator):
        evaluator.update_metric("m", 0.4)
        assert evaluator.should_evolve(threshold=0.7) is True

    def test_high_score_but_below_metric_threshold(
        self, evaluator: FitnessEvaluator
    ):
        evaluator.register_metric("a", threshold=0.9)
        evaluator.update_metric("a", 0.85)
        # overall = 0.85 >= 0.7 but metric "a" < its 0.9 threshold
        assert evaluator.should_evolve(threshold=0.7) is True

    def test_all_healthy_no_evolve(self, evaluator: FitnessEvaluator):
        evaluator.register_metric("a", threshold=0.5)
        evaluator.update_metric("a", 0.95)
        assert evaluator.should_evolve(threshold=0.7) is False
