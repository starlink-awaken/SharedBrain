from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Layer: L3
Owner: '@Engineer'
Summary: 'NectarMarket — configurable weight multipliers + scarcity + utilization-based adjustment for dynamic Nectar pricing.'
Tags:
- nectar
- market
- economy
- dynamic-pricing
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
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



from dataclasses import dataclass, field


@dataclass
class NectarMarket:
    """Dynamic Nectar weight market.

    Allows per-domain weight multipliers and utilization-based weight
    adjustment so the Nectar formula accounts for relative task scarcity
    and historical worker utility.

    Attributes:
        domain_weights: Per-domain weight multipliers (default 1.0 for unknown).
        base_weights:   W1..W4 tuple, must sum to 1.0.
        scale:          Max Nectar per transaction (100.0 default).
    """

    domain_weights: dict[str, float] = field(default_factory=dict)
    base_weights: tuple[float, float, float, float] = (0.30, 0.25, 0.30, 0.15)
    scale: float = 100.0

    # ── Scarcity ──────────────────────────────────────────────────────────────

    def scarcity_factor(self, domain: str) -> float:
        """Return the domain weight multiplier (1.0 for unknown domains).

        Args:
            domain: Domain identifier string.

        Returns:
            Multiplier ≥ 0.0, defaults to 1.0 if domain is not registered.
        """
        return self.domain_weights.get(domain, 1.0)

    def set_domain_weight(self, domain: str, weight: float) -> None:
        """Persist a domain weight multiplier.

        Args:
            domain: Domain identifier string.
            weight: Multiplier value (should be > 0.0).
        """
        self.domain_weights[domain] = weight

    # ── Utilization-based adjustment ──────────────────────────────────────────

    def adjust_weights(
        self,
        domain: str,
        utilization: float,
    ) -> tuple[float, float, float, float]:
        """Return adjusted W1..W4 based on domain utilization.

        Rules:
        - utilization > 0.8 → boost W3 (utility_delivered) by up to 20%
        - utilization < 0.2 → boost W1 (intent_quality) by up to 10%
        - Final tuple is always normalized so sum == 1.0.

        Args:
            domain:      Domain string (used for scarcity lookup; not yet
                         applied to normalization, reserved for future use).
            utilization: Current domain utilization rate in [0.0, 1.0].

        Returns:
            Normalized (W1, W2, W3, W4) tuple summing to 1.0.
        """
        w1, w2, w3, w4 = self.base_weights

        if utilization > 0.8:
            # Scale boost linearly from 0% at 0.8 to 20% at 1.0
            boost = 0.20 * (utilization - 0.8) / 0.2
            w3 = w3 * (1.0 + boost)
        elif utilization < 0.2:
            # Scale boost linearly from 0% at 0.2 to 10% at 0.0
            boost = 0.10 * (0.2 - utilization) / 0.2
            w1 = w1 * (1.0 + boost)

        # Normalize so weights sum exactly to 1.0
        total = w1 + w2 + w3 + w4
        if total <= 0.0:
            return self.base_weights
        return (w1 / total, w2 / total, w3 / total, w4 / total)

    # ── AMM integration ──────────────────────────────────────────────────────

    def get_eu_reputation_quote(
        self,
        eu_amount: float,
        pool: object | None = None,
    ) -> dict[str, float]:
        """Return a price quote for swapping *eu_amount* EU → Reputation.

        If *pool* (an ``AMMPool`` instance) is provided the quote uses the
        constant-product formula.  Otherwise falls back to a simple 1:1
        estimate.

        Returns:
            Dict with ``estimated_reputation``, ``spot_price``, and
            ``price_impact``.
        """
        if pool is not None:
            fee = eu_amount * pool.fee_rate
            net_in = eu_amount - fee
            est = pool.quote(net_in, pool.reserve_eu, pool.reserve_reputation)
            return {
                "estimated_reputation": est,
                "spot_price": pool.spot_price_rep_per_eu,
                "price_impact": net_in / (pool.reserve_eu + net_in),
            }
        return {
            "estimated_reputation": eu_amount,
            "spot_price": 1.0,
            "price_impact": 0.0,
        }

    # ── Serialization ─────────────────────────────────────────────────────────

    def to_dict(self) -> dict[str, object]:
        """Serialize market state to a plain dictionary.

        Returns:
            Dict with keys: domain_weights, base_weights, scale.
        """
        return {
            "domain_weights": dict(self.domain_weights),
            "base_weights": list(self.base_weights),
            "scale": self.scale,
        }
