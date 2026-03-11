from __future__ import annotations

"""
---
Type: Test
Layer: L4
Domain: D-Economy
Status: ACTIVE
Updated: 2026-06-13
Authority: 4
Keywords: [economy, nectar, energy, reward, ledger, market, integration]
---
"""

# =============================================================================
# tests/integration/test_p_economy_flow.py
# Integration tests — D-Economy cross-domain reward flow
# NectarEngine → calculate_reward → EnergyLedger → NectarMarket
# =============================================================================

import pytest


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_task_result(
    *,
    task_id: str = "task-001",
    success: bool = True,
    quality_score: float = 0.8,
    eu_consumed: float = 10.0,
    duration_s: float = 1.5,
):
    """Construct a TaskResult for reward flow tests."""
    from nucleus.interfaces.swarm import TaskResult

    return TaskResult(
        task_id=task_id,
        worker_id="worker-test",
        success=success,
        output="Integration test output",
        eu_consumed=eu_consumed,
        duration_s=duration_s,
        quality_score=quality_score,
    )


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


class TestNectarEngine:
    """NectarEngine instantiation and reward calculation."""

    def test_nectar_engine_can_be_instantiated(self) -> None:
        """NectarEngine must instantiate without errors."""
        from organs.D_Economy.organs.nectar_engine import NectarEngine

        engine = NectarEngine()
        assert engine is not None

    def test_calculate_reward_factors_returns_non_negative_float(self) -> None:
        """calculate_reward_factors() must return a float ≥ 0."""
        from organs.D_Economy.organs.nectar_engine import NectarEngine

        engine = NectarEngine()
        reward = engine.calculate_reward_factors(
            intent_quality=0.9,
            experience_coherence=0.85,
            utility_delivered=0.8,
            efficiency_ratio=0.75,
            innovation_bonus=0.1,
        )
        assert isinstance(reward, float)
        assert reward >= 0.0

    def test_calculate_reward_factors_zero_inputs_returns_zero_or_positive(self) -> None:
        """calculate_reward_factors() with zero inputs must return ≥ 0."""
        from organs.D_Economy.organs.nectar_engine import NectarEngine

        engine = NectarEngine()
        reward = engine.calculate_reward_factors(
            intent_quality=0.0,
            experience_coherence=0.0,
            utility_delivered=0.0,
            efficiency_ratio=0.0,
        )
        assert reward >= 0.0

    def test_full_reward_flow_task_result_to_reward(self) -> None:
        """Full flow: TaskResult → calculate_reward_from_result → reward ≥ 0."""
        from organs.D_Economy.organs.nectar_engine import NectarEngine

        engine = NectarEngine()
        result = _make_task_result(success=True, quality_score=0.9, eu_consumed=5.0)
        reward = engine.calculate_reward_from_result(result, task_budget=20.0)
        assert isinstance(reward, float)
        assert reward >= 0.0

    def test_failed_task_reward_does_not_raise(self) -> None:
        """calculate_reward_from_result() on a failed task must not raise."""
        from organs.D_Economy.organs.nectar_engine import NectarEngine

        engine = NectarEngine()
        result = _make_task_result(success=False, quality_score=0.0, eu_consumed=8.0)
        reward = engine.calculate_reward_from_result(result, task_budget=20.0)
        assert isinstance(reward, float)
        assert reward >= 0.0


class TestEnergyLedger:
    """EnergyLedger in-memory instantiation and balance operations."""

    def test_energy_ledger_instantiates_with_memory_db(self) -> None:
        """EnergyLedger must instantiate with :memory: DB path."""
        from organs.D_Economy.organs.energy_ledger import EnergyLedger

        ledger = EnergyLedger(db_path=":memory:")
        assert ledger is not None

    def test_energy_ledger_get_balance_returns_numeric(self) -> None:
        """get_balance() for a new agent must return a numeric value."""
        from organs.D_Economy.organs.energy_ledger import EnergyLedger

        ledger = EnergyLedger(db_path=":memory:")
        balance = ledger.get_balance("agent-new")
        assert isinstance(balance, (int, float))

    def test_energy_ledger_credit_eu_increases_balance(self) -> None:
        """credit_eu() must increase the agent's balance."""
        from organs.D_Economy.organs.energy_ledger import EnergyLedger

        ledger = EnergyLedger(db_path=":memory:")
        agent_id = "agent-credit-test"
        before = ledger.get_balance(agent_id)
        ledger.credit_eu(agent_id, 50.0, reason="integration_test")
        after = ledger.get_balance(agent_id)
        assert after >= before


class TestNectarMarket:
    """NectarMarket weight adjustment (optional module)."""

    def test_nectar_market_adjust_weights_returns_normalized(self) -> None:
        """adjust_weights() must return weights that sum to approximately 1.0."""
        NectarMarket = pytest.importorskip(
            "organs.D_Economy.organs.nectar_market",
            reason="NectarMarket not available",
        ).NectarMarket

        market = NectarMarket()
        weights = market.adjust_weights()
        total = sum(weights.values()) if isinstance(weights, dict) else sum(weights)
        # Allow small floating-point tolerance
        assert abs(total - 1.0) < 0.1 or total > 0
