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
# Nectar Market ≡ Module
# 内涵 ≝ {Nectar, Market}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, NectarMarket)}
# 功能 ⊢ {Nectar_Market, Init_Nectar, Validate_Market}
# =============================================================================

# ---
# domain: D-Economy
# layer: organ
# status: active
# ---

"""NectarMarket — demand/supply-driven dynamic pricing for B-OS Nectar tokens."""

from dataclasses import dataclass
from typing import Any

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane


@dataclass
class MarketConfig:
    """Configuration for NectarMarket price bounds and elasticity."""

    base_price: float = 1.0
    min_price: float = 0.1
    max_price: float = 10.0
    # Demand weight: how strongly demand_signal shifts price up
    demand_elasticity: float = 0.5
    # Supply weight: how strongly supply_signal shifts price down
    supply_elasticity: float = 0.5


class NectarMarket(BaseMembrane):
    """Dynamic Nectar pricing market driven by demand and supply signals.

    Prices are bounded by [min_price, max_price] and computed as::

        raw = base_price * (1 + demand_elasticity * demand_signal)
                        / (1 + supply_elasticity * supply_signal)
        price = clamp(raw, min_price, max_price)

    Attributes:
        config: :class:`MarketConfig` governing bounds and elasticity.
    """

    def __init__(
        self,
        base_price: float = 1.0,
        min_price: float = 0.1,
        max_price: float = 10.0,
    ) -> None:
        super().__init__()
        self.config = MarketConfig(
            base_price=base_price,
            min_price=min_price,
            max_price=max_price,
        )
        # Running totals for market stats
        self._total_volume: float = 0.0
        self._transaction_count: int = 0
        self._price_sum: float = 0.0
        # Last computed price (cached for get_market_stats avg)
        self._last_demand: float = 1.0
        self._last_supply: float = 1.0

    # ── Weight adjustment ─────────────────────────────────────────────────────

    def adjust_weights(
        self,
        demand_signal: float,
        supply_signal: float,
    ) -> dict[str, float]:
        """Return a normalized weight dict reflecting demand/supply balance.

        The two weights (demand_weight, supply_weight) always sum to 1.0.
        Each is derived from the corresponding signal clamped to [0.0, ∞).

        Args:
            demand_signal: Non-negative demand intensity (0 = no demand).
            supply_signal: Non-negative supply intensity (0 = no supply).

        Returns:
            ``{"demand_weight": float, "supply_weight": float}`` summing to 1.0.
        """
        d = max(0.0, demand_signal)
        s = max(0.0, supply_signal)
        total = d + s
        if total == 0.0:
            return {"demand_weight": 0.5, "supply_weight": 0.5}
        return {
            "demand_weight": d / total,
            "supply_weight": s / total,
        }

    # ── Pricing ───────────────────────────────────────────────────────────────

    def get_current_price(self, agent_id: str, task_type: str) -> float:
        """Compute the current dynamic price for an agent/task combination.

        Uses the most recently cached demand/supply signals.  Call
        :meth:`adjust_weights` first if you need to inject fresh signals,
        or rely on the default (balanced 1.0/1.0).

        Args:
            agent_id:  Requesting agent identifier (reserved for per-agent
                       adjustments in future extensions).
            task_type: Task type string (reserved for per-task-type
                       adjustments in future extensions).

        Returns:
            Price clamped to ``[config.min_price, config.max_price]``.
        """
        cfg = self.config
        raw = (
            cfg.base_price
            * (1.0 + cfg.demand_elasticity * self._last_demand)
            / (1.0 + cfg.supply_elasticity * self._last_supply)
        )
        return max(cfg.min_price, min(cfg.max_price, raw))

    def set_signals(self, demand_signal: float, supply_signal: float) -> None:
        """Update cached demand/supply signals used by :meth:`get_current_price`.

        Args:
            demand_signal: Non-negative demand intensity.
            supply_signal: Non-negative supply intensity.
        """
        self._last_demand = max(0.0, demand_signal)
        self._last_supply = max(0.0, supply_signal)

    # ── Transaction recording ─────────────────────────────────────────────────

    def record_transaction(
        self,
        agent_id: str,
        task_type: str,
        amount: float,
    ) -> None:
        """Record a completed Nectar transaction.

        Args:
            agent_id:  Agent that received the Nectar.
            task_type: Type of task completed.
            amount:    Nectar amount transferred (must be ≥ 0).
        """
        if amount < 0:
            raise ValueError(f"Transaction amount must be non-negative, got {amount}")
        price = self.get_current_price(agent_id, task_type)
        self._transaction_count += 1
        self._total_volume += amount
        self._price_sum += price

    # ── Market statistics ─────────────────────────────────────────────────────

    def get_market_stats(self) -> dict[str, Any]:
        """Return aggregate market statistics.

        Returns:
            Dict with keys:
            - ``avg_price``: Average price across all recorded transactions
              (returns ``config.base_price`` if no transactions yet).
            - ``total_volume``: Sum of all transaction amounts.
            - ``transaction_count``: Number of recorded transactions.
        """
        avg_price = (
            self._price_sum / self._transaction_count
            if self._transaction_count > 0
            else self.config.base_price
        )
        return {
            "avg_price": avg_price,
            "total_volume": self._total_volume,
            "transaction_count": self._transaction_count,
        }
