"""
---
Type: Tests
Status: Active
Layer: L5-Economy
Summary: Edge-case unit tests for NectarEngine.calculate_reward (five-factor formula).
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Nectar Engine ≡ Test
# 内涵 ≝ {Test, Nectar, Engine}
# 外延 ≝ {e | e ∈ D-Economy ∧ implements(e, TestNectarEngine)}
# 功能 ⊢ {Test_Nectar, Nectar_Engine, Engine_Init}
# =============================================================================
import importlib.util
from importlib import import_module
from pathlib import Path

import pytest

if __package__ in {None, ""}:
    bootstrap_path = Path(__file__).with_name("bootstrap.py")
    spec = importlib.util.spec_from_file_location(
        "tests_unit_organs_bootstrap",
        bootstrap_path,
    )
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load bootstrap helper from {bootstrap_path}")
    bootstrap_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bootstrap_module)
    ensure_project_root_on_sys_path = bootstrap_module.ensure_project_root_on_sys_path
else:
    ensure_project_root_on_sys_path = import_module(
        f"{__package__}.bootstrap"
    ).ensure_project_root_on_sys_path

ensure_project_root_on_sys_path()


class TestNectarEngineFiveFactorFormula:
    """Edge-case tests for the five-factor calculate_reward method."""

    @pytest.fixture
    def engine(self):
        from organs.D_Economy.organs.nectar_engine import NectarEngine

        return NectarEngine()

    # -- 1. maximum inputs produce max reward ---------------------------------

    def test_max_inputs_produce_max_base_reward(self, engine):
        """All factors = 1.0, no bonus → reward == 100.0."""
        reward = engine.calculate_reward_factors(
            intent_quality=1.0,
            experience_coherence=1.0,
            utility_delivered=1.0,
            efficiency_ratio=1.0,
        )
        assert reward == 100.0

    # -- 2. zero inputs produce zero reward -----------------------------------

    def test_zero_inputs_produce_zero_reward(self, engine):
        """All factors = 0.0, no bonus → reward == 0.0."""
        reward = engine.calculate_reward_factors(
            intent_quality=0.0,
            experience_coherence=0.0,
            utility_delivered=0.0,
            efficiency_ratio=0.0,
        )
        assert reward == 0.0

    # -- 3. innovation bonus is capped at 0.5 × SCALE -------------------------

    def test_innovation_bonus_capped(self, engine):
        """innovation_bonus > 0.5 is clamped to 0.5."""
        reward_capped = engine.calculate_reward_factors(
            intent_quality=0.0,
            experience_coherence=0.0,
            utility_delivered=0.0,
            efficiency_ratio=0.0,
            innovation_bonus=999.0,  # way over the cap
        )
        # Max bonus is 0.5 × 100 = 50
        assert reward_capped == 50.0

    # -- 4. out-of-range inputs raise ValueError ------------------------------

    def test_out_of_range_raises_value_error(self, engine):
        """Negative factor value raises ValueError."""
        with pytest.raises(ValueError, match="intent_quality"):
            engine.calculate_reward_factors(
                intent_quality=-0.1,
                experience_coherence=0.5,
                utility_delivered=0.5,
                efficiency_ratio=0.5,
            )

    def test_over_range_raises_value_error(self, engine):
        """Factor > 1.0 raises ValueError."""
        with pytest.raises(ValueError, match="efficiency_ratio"):
            engine.calculate_reward_factors(
                intent_quality=0.5,
                experience_coherence=0.5,
                utility_delivered=0.5,
                efficiency_ratio=1.5,
            )

    # -- 5. weighted-sum formula correctness ----------------------------------

    def test_weighted_sum_formula(self, engine):
        """Verify the formula: (0.5×0.30 + 0.5×0.25 + 0.5×0.30 + 0.5×0.15) × 100."""
        reward = engine.calculate_reward_factors(
            intent_quality=0.5,
            experience_coherence=0.5,
            utility_delivered=0.5,
            efficiency_ratio=0.5,
            innovation_bonus=0.0,
        )
        expected = (0.5 * 0.30 + 0.5 * 0.25 + 0.5 * 0.30 + 0.5 * 0.15) * 100.0
        assert abs(reward - expected) < 1e-6

    # -- 6. result is rounded to two decimal places ---------------------------

    def test_result_rounded_to_2dp(self, engine):
        """Return value has at most 2 decimal places."""
        reward = engine.calculate_reward_factors(
            intent_quality=1 / 3,
            experience_coherence=1 / 3,
            utility_delivered=1 / 3,
            efficiency_ratio=1 / 3,
        )
        assert reward == round(reward, 2)
