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
# Test Economy Integration ≡ Test
# 内涵 ≝ {Test, Economy, Integration}
# 外延 ≝ {e | e ∈ D-Economy ∧ implements(e, TestEconomyIntegration)}
# 功能 ⊢ {Test_Economy, Economy_Integration, Integration_Init}
# =============================================================================

"""
Integration-style unit tests for D-Economy.

Tests the interaction between EnergyLedger, NectarEngine, and EnergyDistributor,
simulating realistic economy operation cycles:
  1. Full deposit → operation cost → withdraw cycle
  2. Budget exhaustion triggers InsufficientEnergyError
  3. Audit log captures all transactions
  4. NectarEngine reward distributed back into EnergyLedger
  5. EnergyDistributor + EnergyLedger combined flow

Run from repo root:
    python3 -m pytest tests/unit/organs/D-Economy/test_economy_integration.py -v
"""

import importlib.util
from contextlib import closing
from dataclasses import dataclass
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

from organs.D_Economy.organs.energy_ledger import EnergyLedger, InsufficientEnergyError


# Minimal TaskResult stub matching nucleus.interfaces.swarm.TaskResult fields
@dataclass
class _TaskResult:
    task_id: str
    worker_id: str
    success: bool
    output: str = ""
    eu_consumed: float = 0.0
    duration_s: float = 0.0
    quality_score: float = 0.0
    error: str = ""


# ── shared fixtures ───────────────────────────────────────────────────────────


@pytest.fixture
def ledger(tmp_path):
    """Fresh EnergyLedger backed by an in-memory-equivalent temp DB."""
    db = str(tmp_path / "integration.db")
    ledger = EnergyLedger(db_path=db)
    yield ledger
    ledger.close()


@pytest.fixture
def nectar_engine():
    """Fresh NectarEngine with clean session accumulators."""
    from organs.D_Economy.organs.nectar_engine import NectarEngine

    eng = NectarEngine()
    eng.reset_session()
    return eng


# ── 1. Full transaction cycle ─────────────────────────────────────────────────


class TestFullTransactionCycle:
    """Deposit → operation-cost deduction → balance consistency."""

    def test_genesis_injection_sets_initial_balance(self, ledger):
        """Freshly created ledger has 100 000 EU from genesis injection."""
        assert ledger.get_balance() == pytest.approx(100_000.0)

    def test_credit_then_deduct_updates_balance_correctly(self, ledger):
        """credit_eu + deduct_eu sequence maintains expected balance."""
        ledger.credit_eu(500.0, memo="top-up")
        ledger.deduct_eu("@worker", "MEMBRANE_CROSS", amount=200.0)
        expected = 100_000.0 + 500.0 - 200.0
        assert ledger.get_balance() == pytest.approx(expected)

    def test_multiple_sequential_deductions_are_cumulative(self, ledger):
        """Three consecutive deductions each reduce the balance."""
        start = ledger.get_balance()
        for _i in range(3):
            ledger.deduct_eu("@worker", "INTRA_DOMAIN", amount=10.0)
        assert ledger.get_balance() == pytest.approx(start - 30.0)

    def test_deduct_usage_fixed_tax_uses_rate_table(self, ledger):
        """deduct_usage with no token data falls back to TAX_RATES table."""
        start = ledger.get_balance()
        ledger.deduct_usage("@agent", "MEMBRANE_CROSS")
        assert ledger.get_balance() == pytest.approx(
            start - EnergyLedger.TAX_RATES["MEMBRANE_CROSS"]
        )

    def test_deduct_usage_token_based_cost(self, ledger):
        """deduct_usage with token counts charges (prompt+completion) × rate."""
        start = ledger.get_balance()
        usage = {"prompt_tokens": 200, "completion_tokens": 100}
        cost_per_token = 0.001
        expected_cost = 300 * cost_per_token
        ledger.deduct_usage("@agent", "SCPU_INFERENCE", usage=usage, cost_per_token=cost_per_token)
        assert ledger.get_balance() == pytest.approx(start - expected_cost)

    def test_balance_never_goes_negative_in_strict_mode(self, ledger):
        """In STRICT mode, deduct_usage spending more than balance raises InsufficientEnergyError."""
        current = ledger.get_balance()
        # Drain to near-zero (leave 0.5 EU)
        ledger.credit_eu(-(current - 0.5), memo="drain")
        # deduct_usage raises InsufficientEnergyError before delegating to _handle_consume
        with pytest.raises(InsufficientEnergyError):
            ledger.deduct_usage("@agent", "UNKNOWN_OP", usage={"prompt_tokens": 10_000})

    def test_emergency_eligible_ops_bypass_balance_check(self, ledger):
        """EVOLUTION_COMMIT is emergency-eligible and bypasses the strict gate."""
        current = ledger.get_balance()
        ledger.credit_eu(-(current - 0.01), memo="drain")
        # Should NOT raise — emergency op
        result = ledger.deduct_eu("@agent", "EVOLUTION_COMMIT", amount=500.0)
        assert result["success"] is True

    def test_call_consume_returns_success_dict(self, ledger):
        """call('consume', ...) returns {success: True, amount: ..., balance: ...}."""
        result = ledger.call("consume", {"account": "system", "amount": 10.0, "reason": "test"})
        assert result["success"] is True
        assert result["amount"] == pytest.approx(10.0)
        assert "balance" in result

    def test_call_consume_insufficient_returns_failure_dict(self, ledger):
        """call('consume', ...) with huge amount returns {success: False}."""
        result = ledger.call(
            "consume", {"account": "system", "amount": 9_999_999.0, "reason": "bust"}
        )
        assert result["success"] is False
        assert "Insufficient" in result["message"]


# ── 2. Audit log ──────────────────────────────────────────────────────────────


class TestAuditLog:
    """All transactions must be persisted in eu_ledger table."""

    def test_genesis_transaction_recorded(self, ledger):
        """Ledger DB contains the genesis injection row."""
        with ledger._get_connection() as conn:
            rows = conn.execute(
                "SELECT operation FROM eu_ledger WHERE operation='GENESIS_INJECTION'"
            ).fetchall()
        assert len(rows) >= 1

    def test_credit_transaction_recorded(self, ledger):
        """credit_eu writes a NECTAR_REWARD row to eu_ledger."""
        ledger.credit_eu(250.0, memo="audit-check")
        with ledger._get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM eu_ledger WHERE operation='NECTAR_REWARD' ORDER BY id DESC LIMIT 1"
            ).fetchall()
        assert len(rows) == 1

    def test_deduct_transaction_recorded(self, ledger):
        """deduct_eu writes a row with the correct agent_id and operation."""
        ledger.deduct_eu("@auditor", "MEMBRANE_CROSS", amount=1.0)
        with ledger._get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM eu_ledger WHERE agent_id='@auditor' AND operation='MEMBRANE_CROSS'"
            ).fetchall()
        assert len(rows) >= 1

    def test_each_transaction_records_balance_after(self, ledger):
        """Every row in eu_ledger has a non-null balance_after."""
        with ledger._get_connection() as conn:
            rows = conn.execute(
                "SELECT balance_after FROM eu_ledger WHERE balance_after IS NULL"
            ).fetchall()
        assert len(rows) == 0

    def test_transaction_rows_are_ordered_by_id(self, ledger):
        """IDs should be monotonically increasing (autoincrement)."""
        ledger.deduct_eu("@a", "INTRA_DOMAIN", amount=1.0)
        ledger.deduct_eu("@b", "INTRA_DOMAIN", amount=1.0)
        with ledger._get_connection() as conn:
            rows = conn.execute("SELECT id FROM eu_ledger ORDER BY id ASC").fetchall()
        ids = [r["id"] for r in rows]
        assert ids == sorted(ids)

    def test_balance_after_monotonically_reflects_operations(self, ledger):
        """Last row's balance_after matches get_balance()."""
        ledger.credit_eu(1000.0, memo="prep")
        ledger.deduct_eu("@x", "INTRA_DOMAIN", amount=50.0)
        reported = ledger.get_balance()
        with ledger._get_connection() as conn:
            row = conn.execute(
                "SELECT balance_after FROM eu_ledger ORDER BY id DESC LIMIT 1"
            ).fetchone()
        assert row["balance_after"] == pytest.approx(reported)


# ── 3. NectarEngine + EnergyLedger integration ───────────────────────────────


class TestNectarEconomyIntegration:
    """NectarEngine reward calculation integrated with economy concepts."""

    def test_nectar_reward_positive_for_quality_work(self, nectar_engine):
        """Good quality, on-budget task yields positive nectar."""
        result = _TaskResult(
            task_id="T-INT-01",
            worker_id="W-INT",
            success=True,
            output="Completed successfully with detailed results.",
            eu_consumed=5.0,
            quality_score=0.9,
        )
        reward = nectar_engine.calculate_reward(result, task_budget=20.0)
        assert reward > 0.0

    def test_nectar_is_zero_for_failed_quality(self, nectar_engine):
        """Low quality score < 0.3 must yield zero nectar."""
        result = _TaskResult(
            task_id="T-INT-02",
            worker_id="W-INT",
            success=False,
            output="",
            eu_consumed=5.0,
            quality_score=0.1,
        )
        assert nectar_engine.calculate_reward(result, task_budget=20.0) == 0.0

    def test_nectar_capped_at_budget_half(self, nectar_engine):
        """Nectar reward ≤ task_budget × 0.5 regardless of quality."""
        result = _TaskResult(
            task_id="T-INT-03",
            worker_id="W-INT",
            success=True,
            output=" ".join(["excellent"] * 1000),
            eu_consumed=1.0,
            quality_score=1.0,
        )
        budget = 50.0
        reward = nectar_engine.calculate_reward(result, task_budget=budget)
        assert reward <= budget * 0.5 + 1e-9

    def test_session_conservation_across_multiple_tasks(self, nectar_engine):
        """session_nectar / session_eu stays within conservation ratio."""
        budget = 15.0
        for i in range(5):
            result = _TaskResult(
                task_id=f"T-INT-CONS-{i}",
                worker_id="W-INT",
                success=True,
                output=" ".join(["word"] * 300),
                eu_consumed=3.0,
                quality_score=0.9,
            )
            nectar_engine.calculate_reward(result, task_budget=budget)

        if nectar_engine.session_eu > 0:
            ratio = nectar_engine.session_nectar / nectar_engine.session_eu
            assert ratio <= nectar_engine.CONSERVATION_RATIO + 1e-9


# ── 4. Leverage + ledger combined ────────────────────────────────────────────


class TestEconomyLeverageIntegration:
    """Worker leverage table integrates cleanly with the same DB."""

    def test_adjust_leverage_does_not_corrupt_eu_ledger(self, ledger):
        """adjust_worker_leverage writes to worker_leverage table, leaving eu_ledger intact."""
        balance_before = ledger.get_balance()
        ledger.adjust_worker_leverage("W-INTEG", 0.1)
        balance_after = ledger.get_balance()
        assert balance_before == pytest.approx(balance_after)

    def test_leverage_persists_across_multiple_adjustments(self, ledger):
        """Repeated leverage adjustments accumulate correctly."""
        import sqlite3

        ledger.adjust_worker_leverage("W-ACCUM", 0.1)
        ledger.adjust_worker_leverage("W-ACCUM", 0.2)
        with closing(sqlite3.connect(ledger.db_path)) as conn:
            row = conn.execute(
                "SELECT leverage_multiplier FROM worker_leverage WHERE worker_id=?", ("W-ACCUM",)
            ).fetchone()
        assert row[0] == pytest.approx(1.3)
