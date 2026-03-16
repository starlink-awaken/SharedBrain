"""
---
Type: Organ
Status: ACTIVE
Version: 2.0.0
Summary: >
  AMM (Automated Market Maker) controller — constant-product pool for EU⇄Reputation
  swaps, plus the legacy DynamicPricingEngine for load-aware Nectar pricing.
---
"""
from __future__ import annotations

import logging
import math
from dataclasses import dataclass

_log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Lazy imports — avoids hard failure when running in test isolation
# ---------------------------------------------------------------------------

def _load_oracle():  # noqa: ANN202
    from nucleus.Z_Microkernel.engine.load_oracle import LoadOracle
    return LoadOracle


# ── Data transfer objects ─────────────────────────────────────────────────────

@dataclass(frozen=True)
class SwapResult:
    """Immutable result of a single swap execution."""
    amount_in: float
    amount_out: float
    price_impact: float
    fee: float


@dataclass(frozen=True)
class LPShare:
    """Liquidity provider share receipt."""
    eu_deposited: float
    reputation_deposited: float
    share_minted: float
    total_shares: float


# ── Constant-product AMM pool ────────────────────────────────────────────────

class AMMPool:
    """Constant-product (x·y = k) automated market maker for EU ⇄ Reputation.

    Parameters
    ----------
    reserve_eu : float
        Initial EU reserve in the pool.
    reserve_reputation : float
        Initial Reputation reserve in the pool.
    fee_rate : float
        Swap fee as a fraction (default 0.003 = 0.3 %).
    energy_ledger : object | None
        Optional ``EnergyLedger`` instance used to debit EU from the system
        balance when executing EU-in swaps.
    """

    DEFAULT_FEE_RATE: float = 0.003  # 0.3 %

    def __init__(
        self,
        reserve_eu: float = 10_000.0,
        reserve_reputation: float = 10_000.0,
        fee_rate: float = DEFAULT_FEE_RATE,
        energy_ledger: object | None = None,
    ) -> None:
        if reserve_eu <= 0 or reserve_reputation <= 0:
            raise ValueError("Initial reserves must be positive")
        self.reserve_eu = reserve_eu
        self.reserve_reputation = reserve_reputation
        self.fee_rate = fee_rate
        self._energy_ledger = energy_ledger
        self._total_lp_shares: float = math.sqrt(reserve_eu * reserve_reputation)
        _log.info(
            "AMMPool initialised  EU=%.2f  REP=%.2f  k=%.2f",
            reserve_eu, reserve_reputation, self.invariant,
        )

    # ── Read-only properties ──────────────────────────────────────────────

    @property
    def invariant(self) -> float:
        """Current constant-product invariant (k = x · y)."""
        return self.reserve_eu * self.reserve_reputation

    @property
    def spot_price_eu_per_rep(self) -> float:
        """Marginal price: how many EU per 1 Reputation token."""
        return self.reserve_eu / self.reserve_reputation

    @property
    def spot_price_rep_per_eu(self) -> float:
        """Marginal price: how many Reputation per 1 EU."""
        return self.reserve_reputation / self.reserve_eu

    # ── Quoting ───────────────────────────────────────────────────────────

    @staticmethod
    def quote(amount_in: float, reserve_in: float, reserve_out: float) -> float:
        """Return the output amount for *amount_in* given constant-product.

        Uses the standard formula::

            amount_out = reserve_out - k / (reserve_in + amount_in)
                       = (amount_in * reserve_out) / (reserve_in + amount_in)

        No fee is applied here — the caller should subtract the fee from
        *amount_in* before calling ``quote``.
        """
        if amount_in <= 0:
            raise ValueError("amount_in must be positive")
        if reserve_in <= 0 or reserve_out <= 0:
            raise ValueError("Reserves must be positive")
        return (amount_in * reserve_out) / (reserve_in + amount_in)

    # ── Swap execution ────────────────────────────────────────────────────

    def swap_eu_for_reputation(self, amount: float) -> SwapResult:
        """Trade *amount* EU for Reputation tokens.

        Raises ``ValueError`` if *amount* is non-positive or exceeds
        available EU when an energy_ledger is attached.
        """
        if amount <= 0:
            raise ValueError("Swap amount must be positive")

        fee = amount * self.fee_rate
        net_in = amount - fee

        amount_out = self.quote(net_in, self.reserve_eu, self.reserve_reputation)
        price_impact = self._price_impact(net_in, self.reserve_eu)

        # Optionally debit from energy ledger
        if self._energy_ledger is not None:
            self._energy_ledger.deduct_eu(
                agent_id="amm_pool",
                operation="AMM_SWAP_EU_IN",
                ref_id="",
                amount=amount,
            )

        self.reserve_eu += net_in
        self.reserve_reputation -= amount_out

        _log.debug(
            "swap EU→REP  in=%.4f  out=%.4f  fee=%.4f  impact=%.4f%%",
            amount, amount_out, fee, price_impact * 100,
        )
        return SwapResult(
            amount_in=amount,
            amount_out=amount_out,
            price_impact=price_impact,
            fee=fee,
        )

    def swap_reputation_for_eu(self, amount: float) -> SwapResult:
        """Trade *amount* Reputation for EU tokens."""
        if amount <= 0:
            raise ValueError("Swap amount must be positive")

        fee = amount * self.fee_rate
        net_in = amount - fee

        amount_out = self.quote(net_in, self.reserve_reputation, self.reserve_eu)
        price_impact = self._price_impact(net_in, self.reserve_reputation)

        self.reserve_reputation += net_in
        self.reserve_eu -= amount_out

        _log.debug(
            "swap REP→EU  in=%.4f  out=%.4f  fee=%.4f  impact=%.4f%%",
            amount, amount_out, fee, price_impact * 100,
        )
        return SwapResult(
            amount_in=amount,
            amount_out=amount_out,
            price_impact=price_impact,
            fee=fee,
        )

    # ── Liquidity ─────────────────────────────────────────────────────────

    def add_liquidity(self, eu: float, reputation: float) -> LPShare:
        """Deposit *eu* and *reputation* into the pool.

        The caller should supply tokens in the current pool ratio.  The pool
        mints LP shares proportional to the *smaller* of the two relative
        deposits to prevent unbalanced additions from diluting other LPs.
        """
        if eu <= 0 or reputation <= 0:
            raise ValueError("Liquidity amounts must be positive")

        share_eu = eu / self.reserve_eu
        share_rep = reputation / self.reserve_reputation
        share_frac = min(share_eu, share_rep)
        shares_minted = share_frac * self._total_lp_shares

        self.reserve_eu += eu
        self.reserve_reputation += reputation
        self._total_lp_shares += shares_minted

        _log.info(
            "add_liquidity  EU=+%.2f  REP=+%.2f  shares=%.4f",
            eu, reputation, shares_minted,
        )
        return LPShare(
            eu_deposited=eu,
            reputation_deposited=reputation,
            share_minted=shares_minted,
            total_shares=self._total_lp_shares,
        )

    # ── Internals ─────────────────────────────────────────────────────────

    @staticmethod
    def _price_impact(net_in: float, reserve_in: float) -> float:
        """Approximate price impact as a fraction [0, 1)."""
        return net_in / (reserve_in + net_in)


# ── Legacy load-based pricing engine (preserved for backward compat) ──────────

class DynamicPricingEngine:
    """[PB-5] Load-aware unit pricing for Nectar operations."""

    BASE_PRICE = 1.0
    ALPHA = 2.0

    @classmethod
    def get_current_unit_price(cls) -> float:
        """Price = Base × (1 + α × Load)."""
        load = _load_oracle().get_current_load()
        price = cls.BASE_PRICE * (1.0 + cls.ALPHA * load)
        return round(price, 4)

    @classmethod
    def get_market_report(cls) -> dict:
        return {
            "base_price": cls.BASE_PRICE,
            "load_index": _load_oracle().get_current_load(),
            "current_price": cls.get_current_unit_price(),
            "currency": "Nectar",
        }
