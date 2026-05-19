from __future__ import annotations

"""
---
Type: Tests
Status: ACTIVE
Layer: L3
Summary: 'Unit tests for UtilityScorer marginal utility functions.'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Utility Scorer ≡ Test
# 内涵 ≝ {Test, Utility, Scorer}
# 外延 ≝ {e | e ∈ D-Economy ∧ implements(e, TestUtilityScorer)}
# 功能 ⊢ {Test_Utility, Utility_Scorer, Scorer_Init}
# =============================================================================



import pytest

from tests.unit.organs._compat_loader import resolve_local_bootstrap_helper

ensure_project_root_on_sys_path = resolve_local_bootstrap_helper(__file__, __package__)

from organs.D_Economy.organs.utility_scorer import UtilityScorer

# ── score_task ────────────────────────────────────────────────────────────────


def test_score_task_returns_float():
    s = UtilityScorer()
    result = s.score_task("domain", "type", 0.8, 100.0, 50.0)
    assert isinstance(result, float)


def test_score_task_in_range():
    s = UtilityScorer()
    result = s.score_task("domain", "type", 0.8, 100.0, 50.0)
    assert 0.0 <= result <= 1.0


def test_score_task_perfect_quality_low_latency_low_eu():
    s = UtilityScorer()
    result = s.score_task("domain", "type", 1.0, 0.0, 0.0)
    assert result == pytest.approx(1.0)


def test_score_task_zero_quality_returns_zero():
    s = UtilityScorer()
    result = s.score_task("domain", "type", 0.0, 100.0, 50.0)
    assert result == 0.0


def test_score_task_high_latency_lower_than_low_latency():
    s = UtilityScorer()
    low = s.score_task("domain", "type", 0.9, 100.0, 50.0)
    high = s.score_task("domain", "type", 0.9, 10000.0, 50.0)
    assert low > high


def test_score_task_high_eu_lower_than_low_eu():
    s = UtilityScorer()
    low_eu = s.score_task("domain", "type", 0.9, 100.0, 50.0)
    high_eu = s.score_task("domain", "type", 0.9, 100.0, 500.0)
    assert low_eu > high_eu


def test_score_task_capped_at_one():
    """Even with ideal params, score must not exceed 1.0."""
    s = UtilityScorer()
    result = s.score_task("domain", "type", 1.0, 0.0, 0.0)
    assert result <= 1.0


# ── score_worker ──────────────────────────────────────────────────────────────


def test_score_worker_returns_float():
    s = UtilityScorer()
    result = s.score_worker(0.9, 0.85, 5)
    assert isinstance(result, float)


def test_score_worker_in_range():
    s = UtilityScorer()
    result = s.score_worker(0.9, 0.85, 5)
    assert 0.0 <= result <= 1.0


def test_score_worker_perfect_success_and_quality_single_domain():
    """score_worker(1.0, 1.0, 0) = 1.0 × 1.0 × (1 + log1p(0)/10) = 1.0."""
    s = UtilityScorer()
    result = s.score_worker(1.0, 1.0, 0)
    assert result == pytest.approx(1.0)


def test_score_worker_zero_success_returns_zero():
    s = UtilityScorer()
    result = s.score_worker(0.0, 1.0, 10)
    assert result == 0.0


def test_score_worker_more_domains_higher_score():
    """Breadth bonus: more domain_coverage → higher score (up to cap)."""
    s = UtilityScorer()
    narrow = s.score_worker(0.7, 0.7, 1)
    broad = s.score_worker(0.7, 0.7, 20)
    assert broad >= narrow


def test_score_worker_capped_at_one():
    s = UtilityScorer()
    result = s.score_worker(1.0, 1.0, 1000)
    assert result <= 1.0


# ── marginal_system_utility ───────────────────────────────────────────────────


def test_marginal_system_utility_returns_float():
    s = UtilityScorer()
    result = s.marginal_system_utility(0.5, 10.0)
    assert isinstance(result, float)


def test_marginal_system_utility_low_load_gt_high_load():
    s = UtilityScorer()
    high_load = s.marginal_system_utility(0.9, 10.0)
    low_load = s.marginal_system_utility(0.1, 10.0)
    assert low_load > high_load


def test_marginal_system_utility_capped_at_1_5x():
    """At current_load=0.0, multiplier = 1.0 + 0.5 × 1.0 = 1.5."""
    s = UtilityScorer()
    result = s.marginal_system_utility(0.0, 10.0)
    assert result == pytest.approx(15.0)


def test_marginal_system_utility_full_load_gives_base():
    """At current_load=1.0, multiplier = 1.0 + 0.5 × 0 = 1.0."""
    s = UtilityScorer()
    result = s.marginal_system_utility(1.0, 10.0)
    assert result == pytest.approx(10.0)


def test_marginal_system_utility_zero_task_value():
    s = UtilityScorer()
    result = s.marginal_system_utility(0.5, 0.0)
    assert result == 0.0
