from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 2.1.0
Summary: >
  AMM (Automated Market Maker) controller — constant-product pool for EU⇄Reputation
  swaps, plus the legacy DynamicPricingEngine for load-aware Nectar pricing.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Amm Controller ≡ Module
# 内涵 ≝ {Amm, Controller}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, AmmController)}
# 功能 ⊢ {Amm_Controller, Init_Amm, Validate_Controller}
# =============================================================================



import logging
import math
from dataclasses import dataclass
from typing import Any

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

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
    """Constant-product (x·y = k) automated market maker.

    Parameters
    ----------
    token_name : str
        The name of the secondary token (e.g. "Reputation", "Nectar").
    reserve_eu : float
        Initial EU reserve in the pool.
    reserve_token : float
        Initial token reserve in the pool.
    fee_rate : float
        Swap fee as a fraction (default 0.003 = 0.3 %).
    energy_ledger : object | None
        Optional ``EnergyLedger`` instance used to debit EU from the system
        balance when executing EU-in swaps.
    """

    DEFAULT_FEE_RATE: float = 0.003  # 0.3 %

    def __init__(
        self,
        token_name: str,
        reserve_eu: float = 10_000.0,
        reserve_token: float = 10_000.0,
        fee_rate: float = DEFAULT_FEE_RATE,
        energy_ledger: object | None = None,
        db_path: str = "data/db/core/economy_state.db",
    ) -> None:
        if reserve_eu <= 0 or reserve_token <= 0:
            raise ValueError("Initial reserves must be positive")
        self.token_name = token_name
        self.fee_rate = fee_rate
        self._energy_ledger = energy_ledger

        # [RFC-032] AMM 物理持久化
        import os

        self.db_path = db_path
        if self.db_path != ":memory:":
            os.makedirs(os.path.dirname(self.db_path), exist_ok=True)

        self._init_db()
        loaded = self._load_state()

        if not loaded:
            self.reserve_eu = reserve_eu
            self.reserve_token = reserve_token
            self._total_lp_shares = math.sqrt(reserve_eu * reserve_token)
            self._save_state()

        _log.info(
            "AMMPool [%s] initialised (Loaded=%s) EU=%.2f  TOKEN=%.2f  k=%.2f",
            token_name,
            loaded,
            self.reserve_eu,
            self.reserve_token,
            self.invariant,
        )

    def _init_db(self) -> None:
        import sqlite3

        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS amm_pools (
                    token_name TEXT PRIMARY KEY,
                    reserve_eu REAL NOT NULL,
                    reserve_token REAL NOT NULL,
                    total_lp_shares REAL NOT NULL,
                    last_updated REAL NOT NULL
                )
            """)
            conn.commit()

    def _load_state(self) -> bool:
        import sqlite3

        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            row = conn.execute(
                "SELECT * FROM amm_pools WHERE token_name = ?", (self.token_name,)
            ).fetchone()
            if row:
                self.reserve_eu = row["reserve_eu"]
                self.reserve_token = row["reserve_token"]
                self._total_lp_shares = row["total_lp_shares"]
                return True
        return False

    def _save_state(self) -> None:
        import sqlite3
        import time

        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO amm_pools (token_name, reserve_eu, reserve_token, total_lp_shares, last_updated)
                VALUES (?, ?, ?, ?, ?)
            """,
                (
                    self.token_name,
                    self.reserve_eu,
                    self.reserve_token,
                    self._total_lp_shares,
                    time.time(),
                ),
            )
            conn.commit()

    # ── Read-only properties ──────────────────────────────────────────────

    @property
    def invariant(self) -> float:
        """Current constant-product invariant (k = x · y)."""
        return self.reserve_eu * self.reserve_token

    @property
    def spot_price_eu_per_token(self) -> float:
        """Marginal price: how many EU per 1 token."""
        return self.reserve_eu / self.reserve_token

    @property
    def spot_price_token_per_eu(self) -> float:
        """Marginal price: how many tokens per 1 EU."""
        return self.reserve_token / self.reserve_eu

    # ── Quoting ───────────────────────────────────────────────────────────

    @staticmethod
    def quote(amount_in: float, reserve_in: float, reserve_out: float) -> float:
        """Return the output amount for *amount_in* given constant-product."""
        if amount_in <= 0:
            raise ValueError("amount_in must be positive")
        if reserve_in <= 0 or reserve_out <= 0:
            raise ValueError("Reserves must be positive")
        return (amount_in * reserve_out) / (reserve_in + amount_in)

    # ── Swap execution ────────────────────────────────────────────────────

    def swap_eu_for_token(self, amount: float) -> SwapResult:
        """Trade *amount* EU for tokens."""
        if amount <= 0:
            raise ValueError("Swap amount must be positive")

        fee = amount * self.fee_rate
        net_in = amount - fee

        amount_out = self.quote(net_in, self.reserve_eu, self.reserve_token)
        price_impact = self._price_impact(net_in, self.reserve_eu)

        # Optionally debit from energy ledger
        if self._energy_ledger is not None:
            # Note: agent_id matches 'amm_pool' for backward compatibility in ledger audits
            self._energy_ledger.deduct_eu(
                agent_id="amm_pool",
                operation=f"AMM_SWAP_EU_TO_{self.token_name.upper()}",
                ref_id="",
                amount=amount,
            )

        self.reserve_eu += net_in
        self.reserve_token -= amount_out
        self._save_state()  # [RFC-032]

        return SwapResult(
            amount_in=amount,
            amount_out=amount_out,
            price_impact=price_impact,
            fee=fee,
        )

    def swap_token_for_eu(self, amount: float) -> SwapResult:
        """Trade *amount* tokens for EU."""
        if amount <= 0:
            raise ValueError("Swap amount must be positive")

        fee = amount * self.fee_rate
        net_in = amount - fee

        amount_out = self.quote(net_in, self.reserve_token, self.reserve_eu)
        price_impact = self._price_impact(net_in, self.reserve_token)

        self.reserve_token += net_in
        self.reserve_eu -= amount_out
        self._save_state()  # [RFC-032]

        return SwapResult(
            amount_in=amount,
            amount_out=amount_out,
            price_impact=price_impact,
            fee=fee,
        )

    # ── Liquidity provision ──────────────────────────────────────────────

    def add_liquidity(self, eu: float, tokens: float) -> LPShare:
        """Deposit *eu* and *tokens* into the pool, minting LP shares."""
        if eu <= 0:
            raise ValueError("EU deposit must be positive")
        if tokens <= 0:
            raise ValueError("Token deposit must be positive")

        share_minted = self._total_lp_shares * min(
            eu / self.reserve_eu,
            tokens / self.reserve_token,
        )
        self.reserve_eu += eu
        self.reserve_token += tokens
        self._total_lp_shares += share_minted
        self._save_state()  # [RFC-032]

        return LPShare(
            eu_deposited=eu,
            reputation_deposited=tokens,
            share_minted=share_minted,
            total_shares=self._total_lp_shares,
        )

    @staticmethod
    def _price_impact(net_in: float, reserve_in: float) -> float:
        """Approximate price impact as a fraction [0, 1)."""
        return net_in / (reserve_in + net_in)


# ── AMM Controller (Evolution V4) ───────────────────────────────────────────


class AMMController(BaseMembrane):
    """[Evolution V4] Controller for AMM operations via BOS-URI."""

    def __init__(self, energy_ledger: object | None = None) -> None:
        super().__init__(metadata_path="organs/D-Economy/organs/amm_controller.py")
        self.rep_pool = AMMPool("Reputation", energy_ledger=energy_ledger)
        self.nectar_pool = AMMPool(
            "Nectar", reserve_eu=5000.0, reserve_token=5000.0, energy_ledger=energy_ledger
        )

    def call(self, action: str, params: dict[str, Any]) -> dict[str, Any]:
        """Handle BOS-URI calls."""
        try:
            if action == "swap":
                return self._handle_swap(params)
            elif action == "status":
                return self._handle_status(params)
            elif action == "add_liquidity":
                return self._handle_add_liquidity(params)
            return {"status": "error", "message": f"Unknown AMM action: {action}"}
        except Exception as e:  # noqa: BLE001
            return {"status": "error", "message": str(e)}

    def _handle_swap(self, params: dict[str, Any]) -> dict[str, Any]:
        token = params.get("token", "reputation").lower()
        direction = params.get("direction", "eu_to_token")
        amount = float(params.get("amount", 0.0))

        pool = self.nectar_pool if token == "nectar" else self.rep_pool

        if direction == "eu_to_token":
            res = pool.swap_eu_for_token(amount)
        else:
            res = pool.swap_token_for_eu(amount)

        return {
            "status": "success",
            "token": pool.token_name,
            "amount_in": res.amount_in,
            "amount_out": res.amount_out,
            "price_impact": res.price_impact,
            "fee": res.fee,
        }

    def _handle_status(self, params: dict[str, Any]) -> dict[str, Any]:
        token = params.get("token", "all").lower()

        data = {}
        if token in ("reputation", "all"):
            data["reputation"] = {
                "reserve_eu": self.rep_pool.reserve_eu,
                "reserve_token": self.rep_pool.reserve_token,
                "spot_price": self.rep_pool.spot_price_eu_per_token,
            }
        if token in ("nectar", "all"):
            data["nectar"] = {
                "reserve_eu": self.nectar_pool.reserve_eu,
                "reserve_token": self.nectar_pool.reserve_token,
                "spot_price": self.nectar_pool.spot_price_eu_per_token,
            }

        return {"status": "success", "data": data}

    def _handle_add_liquidity(self, params: dict[str, Any]) -> dict[str, Any]:
        token = params.get("token", "reputation").lower()
        eu = float(params.get("eu", 0.0))
        tokens = float(params.get("tokens", 0.0))

        pool = self.nectar_pool if token == "nectar" else self.rep_pool
        res = pool.add_liquidity(eu, tokens)

        return {
            "status": "success",
            "token": pool.token_name,
            "shares_minted": res.share_minted,
            "total_shares": res.total_shares,
        }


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
