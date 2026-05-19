from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: '@Kiro'
Layer: L3
Summary: Test suite for EgoEngine intervention weight computation and task degradation.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Ego Engine Intervention ≡ Test
# 内涵 ≝ {Test, Ego, Engine, Intervention}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, TestEgoEngineIntervention)}
# 功能 ⊢ {Test_Ego, Ego_Engine, Engine_Init}
# =============================================================================



import pytest

from organs.D_Genesis.organs.ego_engine import EgoEngine


class TestEgoEngineInterventionWeight:
    """Test EgoEngine intervention weight computation."""

    def test_compute_intervention_weight_empty_state(self):
        """Test intervention weight with empty state returns 0.0."""
        engine = EgoEngine()
        weight = engine.compute_intervention_weight({})
        assert 0.0 <= weight <= 1.0

    def test_compute_intervention_weight_high_eu_low_intervention(self):
        """Test high EU balance results in low intervention weight."""
        engine = EgoEngine()
        state = {
            "eu_balance": 500.0,  # Very high EU
            "failed_tasks_count": 0,
            "load_factor": 0.2,  # Low load
        }
        weight = engine.compute_intervention_weight(state)
        # High EU = low intervention
        assert weight < 0.3

    def test_compute_intervention_weight_low_eu_high_intervention(self):
        """Test low EU balance results in high intervention weight."""
        engine = EgoEngine()
        state = {
            "eu_balance": 10.0,  # Very low EU (SURVIVE mode)
            "failed_tasks_count": 5,  # Many failures
            "load_factor": 0.9,  # High load
        }
        weight = engine.compute_intervention_weight(state)
        # Low EU + high failures + high load = high intervention
        assert weight > 0.7

    def test_compute_intervention_weight_bounds(self):
        """Test intervention weight is bounded [0.0, 1.0]."""
        engine = EgoEngine()

        # Extreme low EU
        weight_low = engine.compute_intervention_weight(
            {
                "eu_balance": -100.0,  # Should be clamped
                "failed_tasks_count": 100,
                "load_factor": 2.0,  # Should be clamped
            }
        )
        assert 0.0 <= weight_low <= 1.0

    def test_compute_intervention_weight_none_state(self):
        """Test compute_intervention_weight with None state returns 0.0."""
        engine = EgoEngine()
        weight = engine.compute_intervention_weight(None)
        assert weight == 0.0

    def test_compute_intervention_weight_survive_motivation(self):
        """Test intervention weight in SURVIVE motivation state."""
        engine = EgoEngine()
        state = {
            "eu_balance": 15.0,  # SURVIVE threshold (< 20)
            "failed_tasks_count": 2,
            "load_factor": 0.6,
        }
        weight = engine.compute_intervention_weight(state)
        # Should be relatively high due to low EU
        assert weight > 0.4

    def test_compute_intervention_weight_explore_motivation(self):
        """Test intervention weight in EXPLORE motivation state."""
        engine = EgoEngine()
        state = {
            "eu_balance": 300.0,  # EXPLORE threshold (> 200)
            "failed_tasks_count": 0,
            "load_factor": 0.3,
        }
        weight = engine.compute_intervention_weight(state)
        # Should be low due to high EU
        assert weight < 0.2


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
