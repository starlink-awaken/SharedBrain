from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Layer: L3
Version: 1.0.0
Owner: '@Engineer'
Authority: organs/D-Economy/AGENTS.md
Summary: 'Behavioral tests for D-Economy — EU deduction, low-balance alerts,
  leverage multiplier, and metabolic starvation scenarios.'
Tags:
  - test
  - behavioral
  - economy
  - eu-deduction
  - leverage
  - starvation
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Economy Behavioral ≡ Test
# 内涵 ≝ {Test, Economy, Behavioral}
# 外延 ≝ {e | e ∈ D-Economy ∧ implements(e, TestEconomyBehavioral)}
# 功能 ⊢ {Test_Economy, Economy_Behavioral, Behavioral_Init}
# =============================================================================



import pytest

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_ledger(initial_balance: float = 100.0):
    """Create an in-memory EnergyLedger, bypassing ProjectPaths."""
    from organs.D_Economy.organs.energy_ledger import EnergyLedger

    ledger = EnergyLedger(db_path=":memory:")
    # Seed to the desired initial balance via credit/debit
    current = ledger.get_balance()
    if initial_balance != current:
        ledger.credit_eu(initial_balance - current, memo="test_seed")
    return ledger


# ===========================================================================
# 1. EU deduction on task execution
# ===========================================================================


class TestEUDeductionOnTaskExecution:
    """Verify that EU is actually deducted when an agent runs an operation."""

    def test_deduct_eu_reduces_balance(self):
        """Deducting EU must reduce the ledger balance by the exact amount."""
        ledger = _make_ledger(100.0)
        initial = ledger.get_balance()
        result = ledger.deduct_eu("agent-1", operation="INTRA_DOMAIN", amount=10.0)
        assert result["success"] is True
        assert ledger.get_balance() == pytest.approx(initial - 10.0)

    def test_deduct_eu_returns_correct_balance_in_result(self):
        """Result dict must contain the post-deduction balance."""
        ledger = _make_ledger(50.0)
        result = ledger.deduct_eu("agent-2", amount=5.0)
        assert "balance" in result
        assert result["balance"] == pytest.approx(ledger.get_balance())

    def test_multiple_deductions_are_cumulative(self):
        """Successive deductions compound correctly."""
        ledger = _make_ledger(100.0)
        ledger.deduct_eu("agent-3", amount=20.0)
        ledger.deduct_eu("agent-3", amount=30.0)
        assert ledger.get_balance() == pytest.approx(50.0)

    def test_credit_eu_increases_balance(self):
        """Crediting EU must raise the balance."""
        ledger = _make_ledger(10.0)
        ledger.credit_eu(25.0, memo="reward")
        assert ledger.get_balance() == pytest.approx(35.0)

    def test_deduct_usage_with_token_count(self):
        """deduct_usage with explicit token count uses token-based pricing."""
        from organs.D_Economy.organs.energy_ledger import MetabolicMode

        ledger = _make_ledger(200.0)
        # Force advisory mode so the starvation gate doesn't interfere
        ledger.mode = MetabolicMode.ADVISORY
        initial = ledger.get_balance()
        usage = {"prompt_tokens": 500, "completion_tokens": 200}
        result = ledger.deduct_usage(
            agent_id="agent-llm",
            operation="INTRA_DOMAIN",
            usage=usage,
            cost_per_token=0.001,
        )
        assert result["success"] is True
        expected_cost = 700 * 0.001  # 0.70 EU
        assert ledger.get_balance() == pytest.approx(initial - expected_cost, abs=1e-6)


# ===========================================================================
# 2. EU balance reaches 0 → starvation / low-balance alert
# ===========================================================================


class TestLowBalanceAndStarvation:
    """Verify starvation circuit-breaker fires when balance is exhausted."""

    def test_strict_mode_raises_on_insufficient_eu(self):
        """In STRICT mode, deduct_usage raises InsufficientEnergyError when
        balance < cost and the operation is not emergency-eligible."""
        from organs.D_Economy.organs.energy_ledger import (
            InsufficientEnergyError,
            MetabolicMode,
        )

        ledger = _make_ledger(1.0)
        ledger.mode = MetabolicMode.STRICT
        with pytest.raises(InsufficientEnergyError):
            ledger.deduct_usage(
                agent_id="poor-agent",
                operation="INTRA_DOMAIN",
                usage={"prompt_tokens": 5000, "completion_tokens": 5000},
                cost_per_token=0.001,
            )

    def test_handle_consume_returns_starvation_error_dict(self):
        """_handle_consume returns an error dict with STARVATION error_type
        when the balance is zero and mode is STRICT."""
        from organs.D_Economy.organs.energy_ledger import MetabolicMode

        ledger = _make_ledger(0.0)
        # Ensure balance is truly 0 by draining it
        ledger.mode = MetabolicMode.ADVISORY
        current = ledger.get_balance()
        if current > 0:
            ledger.deduct_eu("drain", amount=current)
        ledger.mode = MetabolicMode.STRICT
        result = ledger._handle_consume(
            {
                "agent_id": "agent-broke",
                "amount": 5.0,
                "operation": "INTRA_DOMAIN",
                "reason": "test",
            }
        )
        assert result["success"] is False
        assert result.get("error_type") == "STARVATION"

    def test_advisory_mode_allows_negative_balance(self):
        """In ADVISORY mode, operations succeed even when balance < 0."""
        from organs.D_Economy.organs.energy_ledger import MetabolicMode

        ledger = _make_ledger(1.0)
        ledger.mode = MetabolicMode.ADVISORY
        # Drain the balance completely
        ledger.deduct_eu("agent-x", amount=1.0)
        # Should succeed (advisory — just records the overdraft)
        result = ledger.deduct_eu("agent-x", amount=5.0)
        assert result["success"] is True
        assert ledger.get_balance() < 0

    def test_emergency_eligible_ops_bypass_circuit_breaker(self):
        """Operations in EMERGENCY_ELIGIBLE_OPS skip the starvation gate."""
        from organs.D_Economy.organs.energy_ledger import (
            EnergyLedger,
            MetabolicMode,
        )

        ledger = _make_ledger(0.0)
        ledger.mode = MetabolicMode.ADVISORY
        ledger.deduct_eu("drain", amount=ledger.get_balance())
        ledger.mode = MetabolicMode.STRICT

        emergency_op = next(iter(EnergyLedger.EMERGENCY_ELIGIBLE_OPS))
        result = ledger._handle_consume(
            {
                "agent_id": "emergency-agent",
                "amount": 1.0,
                "operation": emergency_op,
                "reason": "critical path",
            }
        )
        # Emergency ops must not be blocked by the starvation gate
        assert result["success"] is True


# ===========================================================================
# 3. Leverage multiplier calculation
# ===========================================================================


class TestLeverageMultiplierCalculation:
    """Verify that adjust_worker_leverage correctly updates the leverage table."""

    def test_set_initial_leverage(self):
        """First call creates a leverage entry for the worker."""
        ledger = _make_ledger()
        result = ledger.adjust_worker_leverage("worker-A", delta=0.1)
        assert result is True

    def test_leverage_is_additive(self):
        """Multiple calls accumulate the delta."""
        ledger = _make_ledger()
        ledger.adjust_worker_leverage("worker-B", delta=0.2)
        ledger.adjust_worker_leverage("worker-B", delta=0.3)

        with ledger._get_connection() as conn:
            row = conn.execute(
                "SELECT leverage_multiplier FROM worker_leverage WHERE worker_id = ?",
                ("worker-B",),
            ).fetchone()
        # Base 1.0 + 0.2 = 1.2 on insert, then +0.3 = 1.5
        assert row["leverage_multiplier"] == pytest.approx(1.5)

    def test_negative_delta_reduces_leverage(self):
        """A negative delta decreases the leverage multiplier."""
        ledger = _make_ledger()
        ledger.adjust_worker_leverage("worker-C", delta=0.5)
        ledger.adjust_worker_leverage("worker-C", delta=-0.3)

        with ledger._get_connection() as conn:
            row = conn.execute(
                "SELECT leverage_multiplier FROM worker_leverage WHERE worker_id = ?",
                ("worker-C",),
            ).fetchone()
        assert row["leverage_multiplier"] == pytest.approx(1.2)

    def test_different_workers_independent(self):
        """Leverage changes for one worker do not affect another."""
        ledger = _make_ledger()
        ledger.adjust_worker_leverage("worker-D", delta=1.0)
        ledger.adjust_worker_leverage("worker-E", delta=0.0)

        with ledger._get_connection() as conn:
            row_d = conn.execute(
                "SELECT leverage_multiplier FROM worker_leverage WHERE worker_id = ?",
                ("worker-D",),
            ).fetchone()
            row_e = conn.execute(
                "SELECT leverage_multiplier FROM worker_leverage WHERE worker_id = ?",
                ("worker-E",),
            ).fetchone()
        assert row_d["leverage_multiplier"] == pytest.approx(2.0)
        assert row_e["leverage_multiplier"] == pytest.approx(1.0)


# ===========================================================================
# 4. LLM cost tracking
# ===========================================================================


class TestLLMCostTracking:
    """Verify LLM call costs are properly recorded in the ledger."""

    def test_record_llm_cost_deducts_eu(self):
        """record_llm_cost must debit the specified cost_eu from the balance."""
        from organs.D_Economy.organs.energy_ledger import MetabolicMode

        ledger = _make_ledger(500.0)
        ledger.mode = MetabolicMode.ADVISORY
        initial = ledger.get_balance()
        result = ledger.record_llm_cost(
            provider="anthropic",
            model="claude-3-5-sonnet",
            tokens_used=1000,
            cost_eu=2.5,
        )
        assert result["success"] is True
        assert ledger.get_balance() == pytest.approx(initial - 2.5)

    def test_record_llm_cost_memo_contains_provider(self):
        """The ledger memo should capture provider and model information."""
        from organs.D_Economy.organs.energy_ledger import MetabolicMode

        ledger = _make_ledger(500.0)
        ledger.mode = MetabolicMode.ADVISORY
        ledger.record_llm_cost(
            provider="openai",
            model="gpt-4o",
            tokens_used=200,
            cost_eu=0.1,
        )
        with ledger._get_connection() as conn:
            row = conn.execute("SELECT memo FROM eu_ledger ORDER BY id DESC LIMIT 1").fetchone()
        assert "openai" in row["memo"]
        assert "gpt-4o" in row["memo"]
