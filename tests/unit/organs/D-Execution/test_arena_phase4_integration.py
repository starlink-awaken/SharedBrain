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
# Test Arena Phase4 Integration ≡ Test
# 内涵 ≝ {Test, Arena, Phase4, Integration}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestArenaPhase4Integration)}
# 功能 ⊢ {Test_Arena, Arena_Phase4, Phase4_Init}
# =============================================================================

"""
---
Type: Test
Status: ACTIVE
Layer: L3-Execution
Version: 1.0.0
Owner: '@Kiro'
Authority: organs/D-Execution/AGENTS.md
Created: 2026-03-07
Updated: 2026-03-07
Summary: Arena × Symphony Phase 4 (Polishing) integration tests — self-review, exit conditions, benchmark scoring
Tags:
  - test
  - arena
  - symphony
  - phase4
  - polishing
  - integration
---

Unit tests: Arena × Symphony Phase 4 (Polishing) integration.

Verifies:
- run_arena_self_review() returns a dict with the correct keys
- run_arena_self_review() persists self_review_score into context
- check_exit_conditions() includes the arena_reviewed key
- BenchmarkResult.overall_score() computes correctly
- BenchmarkResult.summary_dict() returns the correct shape
"""

import pytest

from conductor.arena.arena import BenchmarkResult, ScenarioResult
from organs.D_Execution.organs.symphony.stage_manager import PolishingStageHelper, StageManager

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_polishing_helper(context: dict | None = None) -> PolishingStageHelper:
    sm = StageManager(initial_context=context or {})
    return PolishingStageHelper(sm)


def _make_scenario_result(success: bool, density: float) -> ScenarioResult:
    sr = ScenarioResult(
        scenario_id="s1",
        name="Test",
        success=success,
        duration_s=0.01,
        raw_result=None,
    )
    sr.accuracy = density
    sr.efficiency = 1.0
    sr.economy = 1.0
    sr.autonomy = 1.0
    sr.intelligence_density = density
    return sr


# ---------------------------------------------------------------------------
# BenchmarkResult.overall_score()
# ---------------------------------------------------------------------------


class TestBenchmarkResultOverallScore:
    def test_empty_scenarios_returns_zero(self):
        br = BenchmarkResult()
        assert br.overall_score() == 0.0

    def test_single_scenario(self):
        br = BenchmarkResult()
        br.scenarios.append(_make_scenario_result(True, 0.8))
        assert br.overall_score() == pytest.approx(0.8)

    def test_multiple_scenarios_average(self):
        br = BenchmarkResult()
        br.scenarios.append(_make_scenario_result(True, 1.0))
        br.scenarios.append(_make_scenario_result(True, 0.0))
        assert br.overall_score() == pytest.approx(0.5)

    def test_overall_score_equals_overall_density(self):
        br = BenchmarkResult()
        br.scenarios.append(_make_scenario_result(True, 0.75))
        assert br.overall_score() == br.overall_density()


# ---------------------------------------------------------------------------
# BenchmarkResult.summary_dict()
# ---------------------------------------------------------------------------


class TestBenchmarkResultSummaryDict:
    def test_returns_expected_keys(self):
        br = BenchmarkResult()
        br.finished_at = br.started_at + 1.0
        sd = br.summary_dict()
        assert set(sd.keys()) == {
            "total_scenarios",
            "passed",
            "failed",
            "overall_score",
            "duration_s",
        }

    def test_correct_counts(self):
        br = BenchmarkResult()
        br.scenarios.append(_make_scenario_result(True, 1.0))
        br.scenarios.append(_make_scenario_result(False, 0.0))
        br.finished_at = br.started_at + 2.5
        sd = br.summary_dict()
        assert sd["total_scenarios"] == 2
        assert sd["passed"] == 1
        assert sd["failed"] == 1
        assert sd["overall_score"] == pytest.approx(0.5, abs=1e-4)
        assert sd["duration_s"] == pytest.approx(2.5, abs=0.1)

    def test_overall_score_rounded(self):
        br = BenchmarkResult()
        br.scenarios.append(_make_scenario_result(True, 1 / 3))
        br.finished_at = br.started_at
        sd = br.summary_dict()
        # Should be rounded to 4 dp
        assert len(str(sd["overall_score"]).split(".")[-1]) <= 4


# ---------------------------------------------------------------------------
# PolishingStageHelper.run_arena_self_review()
# ---------------------------------------------------------------------------


class TestRunArenaSelfReview:
    def test_returns_dict_with_required_keys(self):
        helper = _make_polishing_helper()
        result = helper.run_arena_self_review()
        assert isinstance(result, dict)
        assert "arena_score" in result
        assert "passed" in result
        assert "results" in result
        assert "detail" in result

    def test_arena_score_is_float(self):
        helper = _make_polishing_helper()
        result = helper.run_arena_self_review()
        assert isinstance(result["arena_score"], float)

    def test_passed_is_bool(self):
        helper = _make_polishing_helper()
        result = helper.run_arena_self_review()
        assert isinstance(result["passed"], bool)

    def test_passed_reflects_threshold(self):
        helper = _make_polishing_helper()
        result = helper.run_arena_self_review()
        expected = result["arena_score"] >= 0.70
        assert result["passed"] == expected

    def test_updates_self_review_score_in_context(self):
        helper = _make_polishing_helper()
        result = helper.run_arena_self_review()
        stored = helper._stage_manager.get_context().get("self_review_score")
        assert stored is not None
        assert stored == pytest.approx(result["arena_score"])

    def test_custom_scenario_respected(self):
        """A single always-passing custom scenario should yield high score."""
        helper = _make_polishing_helper()
        custom = [
            {
                "scenario_id": "always_win",
                "name": "Always Win",
                "run": lambda: True,
                "eu_budget": 10,
                "validator": lambda r: r is True,
            }
        ]
        result = helper.run_arena_self_review(scenarios=custom)
        assert result["arena_score"] > 0.0

    def test_detail_is_string(self):
        helper = _make_polishing_helper()
        result = helper.run_arena_self_review()
        assert isinstance(result["detail"], str)
        assert len(result["detail"]) > 0


# ---------------------------------------------------------------------------
# PolishingStageHelper.check_exit_conditions() — arena_reviewed key
# ---------------------------------------------------------------------------


class TestCheckExitConditionsArenaReviewed:
    def test_arena_reviewed_key_present(self):
        helper = _make_polishing_helper()
        conditions = helper.check_exit_conditions()
        assert "arena_reviewed" in conditions

    def test_arena_reviewed_false_when_no_score(self):
        helper = _make_polishing_helper()
        conditions = helper.check_exit_conditions()
        assert conditions["arena_reviewed"] is False

    def test_arena_reviewed_true_when_score_above_threshold(self):
        helper = _make_polishing_helper()
        helper.report_self_review_score(0.75)
        conditions = helper.check_exit_conditions()
        assert conditions["arena_reviewed"] is True

    def test_arena_reviewed_false_when_score_below_threshold(self):
        helper = _make_polishing_helper()
        helper.report_self_review_score(0.65)
        conditions = helper.check_exit_conditions()
        assert conditions["arena_reviewed"] is False

    def test_all_original_keys_still_present(self):
        helper = _make_polishing_helper()
        conditions = helper.check_exit_conditions()
        assert "all_tests_passed" in conditions
        assert "performance_benchmark" in conditions
        assert "self_review_passed" in conditions

    def test_arena_review_sets_arena_reviewed_via_run(self):
        """Running run_arena_self_review() should cause arena_reviewed=True when score>=0.70."""
        helper = _make_polishing_helper()
        result = helper.run_arena_self_review()
        conditions = helper.check_exit_conditions()
        if result["passed"]:
            assert conditions["arena_reviewed"] is True
        else:
            assert conditions["arena_reviewed"] is False
