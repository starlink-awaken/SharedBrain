"""
---
Type: Tests
Status: ACTIVE
Layer: L3
Summary: 'Unit tests for AMMPool constant-product market maker.'
---
"""

from __future__ import annotations

import importlib.util
import math
from importlib import import_module
from pathlib import Path
from unittest.mock import MagicMock

import pytest

# ── Bootstrap (identical to sibling test modules) ─────────────────────────────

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

from organs.D_Economy.organs.amm_controller import AMMPool, LPShare, SwapResult

# ── Fixtures ──────────────────────────────────────────────────────────────────


@pytest.fixture
def pool_factory(tmp_path: Path):
    counter = 0

    def _build(
        token_name: str = "Reputation",
        *,
        reserve_eu: float = 10_000.0,
        reserve_token: float = 10_000.0,
        fee_rate: float = AMMPool.DEFAULT_FEE_RATE,
        energy_ledger: object | None = None,
    ) -> AMMPool:
        nonlocal counter
        db_path = tmp_path / f"amm_pool_{counter}.db"
        counter += 1
        return AMMPool(
            token_name,
            reserve_eu=reserve_eu,
            reserve_token=reserve_token,
            fee_rate=fee_rate,
            energy_ledger=energy_ledger,
            db_path=str(db_path),
        )

    return _build


@pytest.fixture
def pool(pool_factory) -> AMMPool:
    """Balanced 10k/10k pool with default 0.3 % fee."""
    return pool_factory("Reputation")


@pytest.fixture
def pool_with_ledger(pool_factory) -> AMMPool:
    """Pool wired to a mock EnergyLedger for debit verification."""
    ledger = MagicMock()
    return pool_factory(
        "Reputation",
        energy_ledger=ledger,
    )


# ── Constant-product invariant ────────────────────────────────────────────────


class TestInvariant:
    def test_initial_invariant(self, pool: AMMPool) -> None:
        assert pool.invariant == pytest.approx(10_000.0 * 10_000.0)

    def test_invariant_preserved_after_swap_eu(self, pool: AMMPool) -> None:
        k_before = pool.invariant
        pool.swap_eu_for_token(100.0)
        # After fees, k should *increase* slightly (fees stay in the pool)
        assert pool.invariant >= k_before

    def test_invariant_preserved_after_swap_rep(self, pool: AMMPool) -> None:
        k_before = pool.invariant
        pool.swap_token_for_eu(100.0)
        assert pool.invariant >= k_before

    def test_invariant_grows_with_liquidity(self, pool: AMMPool) -> None:
        k_before = pool.invariant
        pool.add_liquidity(1_000.0, 1_000.0)
        assert pool.invariant > k_before


# ── Quote / pricing ───────────────────────────────────────────────────────────


class TestQuote:
    def test_quote_positive(self) -> None:
        out = AMMPool.quote(100.0, 10_000.0, 10_000.0)
        assert out > 0

    def test_quote_formula(self) -> None:
        """amount_out = (amount_in * R_out) / (R_in + amount_in)"""
        out = AMMPool.quote(500.0, 10_000.0, 10_000.0)
        expected = (500.0 * 10_000.0) / (10_000.0 + 500.0)
        assert out == pytest.approx(expected)

    def test_quote_zero_rejects(self) -> None:
        with pytest.raises(ValueError):
            AMMPool.quote(0, 10_000.0, 10_000.0)

    def test_quote_negative_rejects(self) -> None:
        with pytest.raises(ValueError):
            AMMPool.quote(-10, 10_000.0, 10_000.0)

    def test_quote_symmetry(self) -> None:
        """In a balanced pool the output is independent of direction."""
        out_a = AMMPool.quote(100.0, 10_000.0, 10_000.0)
        out_b = AMMPool.quote(100.0, 10_000.0, 10_000.0)
        assert out_a == pytest.approx(out_b)


# ── Swap execution ────────────────────────────────────────────────────────────


class TestSwap:
    def test_swap_eu_returns_swap_result(self, pool: AMMPool) -> None:
        res = pool.swap_eu_for_token(100.0)
        assert isinstance(res, SwapResult)
        assert res.amount_in == 100.0
        assert res.amount_out > 0
        assert res.fee == pytest.approx(100.0 * 0.003)
        assert 0 < res.price_impact < 1

    def test_swap_rep_returns_swap_result(self, pool: AMMPool) -> None:
        res = pool.swap_token_for_eu(100.0)
        assert isinstance(res, SwapResult)
        assert res.amount_in == 100.0
        assert res.amount_out > 0

    def test_swap_eu_updates_reserves(self, pool: AMMPool) -> None:
        eu_before = pool.reserve_eu
        rep_before = pool.reserve_token
        res = pool.swap_eu_for_token(500.0)
        assert pool.reserve_eu > eu_before
        assert pool.reserve_token < rep_before
        assert pool.reserve_token == pytest.approx(rep_before - res.amount_out)

    def test_swap_rep_updates_reserves(self, pool: AMMPool) -> None:
        eu_before = pool.reserve_eu
        rep_before = pool.reserve_token
        res = pool.swap_token_for_eu(500.0)
        assert pool.reserve_token > rep_before
        assert pool.reserve_eu < eu_before
        assert pool.reserve_eu == pytest.approx(eu_before - res.amount_out)

    def test_swap_fee_deducted(self, pool: AMMPool) -> None:
        res = pool.swap_eu_for_token(1_000.0)
        assert res.fee == pytest.approx(1_000.0 * 0.003)

    def test_swap_zero_raises(self, pool: AMMPool) -> None:
        with pytest.raises(ValueError):
            pool.swap_eu_for_token(0)

    def test_swap_negative_raises(self, pool: AMMPool) -> None:
        with pytest.raises(ValueError):
            pool.swap_token_for_eu(-50)


# ── Price impact ──────────────────────────────────────────────────────────────


class TestPriceImpact:
    def test_larger_trade_higher_impact(self, pool: AMMPool, pool_factory) -> None:
        small = pool.swap_eu_for_token(10.0)
        # Re-create pool for a clean comparison
        pool2 = pool_factory("Reputation")
        large = pool2.swap_eu_for_token(5_000.0)
        assert large.price_impact > small.price_impact

    def test_tiny_trade_negligible_impact(self, pool: AMMPool) -> None:
        res = pool.swap_eu_for_token(0.01)
        assert res.price_impact < 0.001  # < 0.1 %


# ── Add liquidity ─────────────────────────────────────────────────────────────


class TestAddLiquidity:
    def test_returns_lp_share(self, pool: AMMPool) -> None:
        lp = pool.add_liquidity(1_000.0, 1_000.0)
        assert isinstance(lp, LPShare)
        assert lp.eu_deposited == 1_000.0
        assert lp.reputation_deposited == 1_000.0
        assert lp.share_minted > 0

    def test_reserves_increase(self, pool: AMMPool) -> None:
        eu0 = pool.reserve_eu
        rep0 = pool.reserve_token
        pool.add_liquidity(500.0, 500.0)
        assert pool.reserve_eu == eu0 + 500.0
        assert pool.reserve_token == rep0 + 500.0

    def test_proportional_shares(self, pool: AMMPool) -> None:
        lp1 = pool.add_liquidity(1_000.0, 1_000.0)
        lp2 = pool.add_liquidity(2_000.0, 2_000.0)
        # Doubling deposit should yield proportionally more shares
        assert lp2.share_minted > lp1.share_minted

    def test_zero_eu_raises(self, pool: AMMPool) -> None:
        with pytest.raises(ValueError):
            pool.add_liquidity(0, 1_000.0)

    def test_negative_reputation_raises(self, pool: AMMPool) -> None:
        with pytest.raises(ValueError):
            pool.add_liquidity(1_000.0, -1.0)


# ── Energy ledger integration ─────────────────────────────────────────────────


class TestLedgerIntegration:
    def test_swap_eu_debits_ledger(self, pool_with_ledger: AMMPool) -> None:
        pool_with_ledger.swap_eu_for_token(200.0)
        ledger = pool_with_ledger._energy_ledger
        ledger.deduct_eu.assert_called_once()
        call_kw = ledger.deduct_eu.call_args
        assert call_kw.kwargs["amount"] == 200.0

    def test_swap_rep_does_not_debit_ledger(self, pool_with_ledger: AMMPool) -> None:
        pool_with_ledger.swap_token_for_eu(200.0)
        pool_with_ledger._energy_ledger.deduct_eu.assert_not_called()

    def test_ledger_deduct_failure_propagates(self, pool_factory) -> None:
        """If the ledger raises InsufficientEnergyError the swap must fail."""
        from organs.D_Economy.organs.energy_ledger import InsufficientEnergyError

        ledger = MagicMock()
        ledger.deduct_eu.side_effect = InsufficientEnergyError(current=5.0, required=200.0)
        pool = pool_factory(
            "Reputation",
            energy_ledger=ledger,
        )
        with pytest.raises(InsufficientEnergyError):
            pool.swap_eu_for_token(200.0)


# ── Constructor validation ────────────────────────────────────────────────────


class TestConstructor:
    def test_zero_reserve_raises(self) -> None:
        with pytest.raises(ValueError):
            AMMPool("Reputation", reserve_eu=0, reserve_token=10_000.0)

    def test_negative_reserve_raises(self) -> None:
        with pytest.raises(ValueError):
            AMMPool("Reputation", reserve_eu=10_000.0, reserve_token=-1.0)

    def test_custom_fee_rate(self, pool_factory) -> None:
        pool = pool_factory("Reputation", reserve_eu=100.0, reserve_token=100.0, fee_rate=0.01)
        res = pool.swap_eu_for_token(10.0)
        assert res.fee == pytest.approx(10.0 * 0.01)

    def test_initial_lp_shares(self, pool_factory) -> None:
        pool = pool_factory("Reputation", reserve_eu=400.0, reserve_token=900.0)
        expected_shares = math.sqrt(400.0 * 900.0)
        assert pool._total_lp_shares == pytest.approx(expected_shares)
