from __future__ import annotations

"""
---
Type: test
Status: ACTIVE
Layer: L0
Summary: 'Unit tests for Architecture Fitness Evaluator'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Architecture Fitness Evaluator ≡ Test
# 内涵 ≝ {Test, Architecture, Fitness, Evaluator}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestArchitectureFitnessEvaluator)}
# 功能 ⊢ {Test_Architecture, Architecture_Fitness, Fitness_Init}
# =============================================================================


import pytest

from bin.devtools.architecture.fitness_evaluator import (
    ArchitectureFitnessEvaluator,
    FitnessReport,
    FitnessScore,
)


class TestEvaluateCoupling:
    def setup_method(self) -> None:
        self.evaluator = ArchitectureFitnessEvaluator()

    def test_evaluate_coupling_low(self) -> None:
        graph = {"mod_a": ["mod_b"], "mod_b": [], "mod_c": [], "mod_d": [], "mod_e": []}
        result = self.evaluator.evaluate_coupling(graph)
        assert result.dimension == "coupling"
        assert result.score >= 8.0

    def test_evaluate_coupling_high(self) -> None:
        graph = {
            "mod_a": ["mod_b", "mod_c", "mod_d"],
            "mod_b": ["mod_a", "mod_c", "mod_d"],
            "mod_c": ["mod_a", "mod_b", "mod_d"],
            "mod_d": ["mod_a", "mod_b", "mod_c"],
        }
        result = self.evaluator.evaluate_coupling(graph)
        assert result.dimension == "coupling"
        assert result.score < 7.0

    def test_evaluate_coupling_empty_graph(self) -> None:
        result = self.evaluator.evaluate_coupling({})
        assert result.dimension == "coupling"
        assert result.score == 10.0


class TestEvaluateCohesion:
    def setup_method(self) -> None:
        self.evaluator = ArchitectureFitnessEvaluator()

    def test_evaluate_cohesion_perfect(self) -> None:
        graph = {
            "mod_a": ["mod_b", "mod_c"],
            "mod_b": ["mod_a"],
            "mod_c": ["mod_a"],
        }
        result = self.evaluator.evaluate_cohesion(graph)
        assert result.dimension == "cohesion"
        assert result.score == 10.0

    def test_evaluate_cohesion_low(self) -> None:
        graph = {
            "mod_a": ["external_1", "external_2"],
            "mod_b": ["external_3"],
        }
        result = self.evaluator.evaluate_cohesion(graph)
        assert result.dimension == "cohesion"
        assert result.score == 0.0


class TestEvaluateComplexity:
    def setup_method(self) -> None:
        self.evaluator = ArchitectureFitnessEvaluator()

    def test_evaluate_complexity_small_modules(self) -> None:
        loc = {"mod_a": 100, "mod_b": 150, "mod_c": 80}
        result = self.evaluator.evaluate_complexity(loc)
        assert result.dimension == "complexity"
        assert result.score == 10.0

    def test_evaluate_complexity_large_modules(self) -> None:
        loc = {"mod_a": 2000, "mod_b": 1500}
        result = self.evaluator.evaluate_complexity(loc)
        assert result.dimension == "complexity"
        assert result.score == 2.0


class TestEvaluateLayering:
    def setup_method(self) -> None:
        self.evaluator = ArchitectureFitnessEvaluator()

    def test_evaluate_layering_no_violations(self) -> None:
        result = self.evaluator.evaluate_layering(0)
        assert result.dimension == "layering"
        assert result.score == 10.0

    def test_evaluate_layering_with_violations(self) -> None:
        result = self.evaluator.evaluate_layering(3)
        assert result.dimension == "layering"
        assert result.score == 4.0


class TestEvaluateAll:
    def setup_method(self) -> None:
        self.evaluator = ArchitectureFitnessEvaluator()

    def test_evaluate_all_generates_report(self) -> None:
        graph = {"mod_a": ["mod_b"], "mod_b": []}
        loc = {"mod_a": 100, "mod_b": 150}
        report = self.evaluator.evaluate_all(graph, loc, 0)

        assert isinstance(report, FitnessReport)
        assert len(report.scores) == 4
        assert report.timestamp  # non-empty ISO string
        dims = {s.dimension for s in report.scores}
        assert dims == {"coupling", "cohesion", "complexity", "layering"}
        assert 0.0 <= report.overall <= 10.0

    def test_evaluate_all_recommendations(self) -> None:
        graph = {
            "mod_a": ["mod_b", "mod_c"],
            "mod_b": ["mod_a", "mod_c"],
            "mod_c": ["mod_a", "mod_b"],
        }
        loc = {"mod_a": 1500, "mod_b": 2000, "mod_c": 1800}
        report = self.evaluator.evaluate_all(graph, loc, 5)

        assert len(report.recommendations) > 0
        rec_text = " ".join(report.recommendations)
        assert "complexity" in rec_text.lower() or "modules" in rec_text.lower()
        assert "layer" in rec_text.lower() or "violations" in rec_text.lower()


class TestCompareReports:
    def setup_method(self) -> None:
        self.evaluator = ArchitectureFitnessEvaluator()

    def test_compare_reports(self) -> None:
        old = FitnessReport(
            scores=[
                FitnessScore(dimension="coupling", score=6.0, details=""),
                FitnessScore(dimension="cohesion", score=8.0, details=""),
                FitnessScore(dimension="complexity", score=7.0, details=""),
                FitnessScore(dimension="layering", score=10.0, details=""),
            ],
            overall=7.75,
            timestamp="2025-01-01T00:00:00+00:00",
        )
        new = FitnessReport(
            scores=[
                FitnessScore(dimension="coupling", score=8.0, details=""),
                FitnessScore(dimension="cohesion", score=7.0, details=""),
                FitnessScore(dimension="complexity", score=7.0, details=""),
                FitnessScore(dimension="layering", score=10.0, details=""),
            ],
            overall=8.0,
            timestamp="2025-02-01T00:00:00+00:00",
        )

        result = self.evaluator.compare_reports(old, new)

        assert result["overall_delta"] == pytest.approx(0.25)
        assert result["dimension_deltas"]["coupling"] == pytest.approx(2.0)
        assert result["dimension_deltas"]["cohesion"] == pytest.approx(-1.0)
        assert "coupling" in result["improved"]
        assert "cohesion" in result["degraded"]
        assert "complexity" not in result["improved"]
        assert "complexity" not in result["degraded"]
