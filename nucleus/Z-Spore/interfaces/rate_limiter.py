from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-GN01-01_differentiation_protocol.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Rate Limiter ≡ Module
# 内涵 ≝ {Rate, Limiter}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, RateLimiter)}
# 功能 ⊢ {Rate_Limiter, Init_Rate, Validate_Limiter}
# =============================================================================

# ---
# domain: nucleus
# layer: interface
# status: active
# ---

from typing import Protocol, runtime_checkable


@runtime_checkable
class IRateLimiter(Protocol):
    """Rate limiter interface for A2A message delivery.

    Implemented by ``organs.D_Immunity.organs.persistent_rate_limiter.PersistentRateLimiter``.
    The nucleus tier depends on this interface only — organs wire the concrete implementation
    at startup via dependency injection (TD-023).
    """

    def check_limit(
        self,
        source: str,
        target: str,
        eu_budget: float = 1.0,
    ) -> tuple[bool, dict]:
        """Check whether the message is within rate limits.

        Args:
            source:    Sending agent identifier.
            target:    Receiving agent identifier.
            eu_budget: Energy-unit cost of the message.

        Returns:
            ``(allowed, info)`` — ``allowed`` is True when the message may
            proceed; ``info`` contains diagnostic details including
            ``reason`` and ``retry_after`` when ``allowed`` is False.
        """
        ...


# ---------------------------------------------------------------------------
# Module-level DI registry — organs wire the concrete implementation here
# at startup so nucleus-layer bridges never need to cross the layer boundary.
# TD-023 / Wave 22.
# ---------------------------------------------------------------------------

_registry: IRateLimiter | None = None


def register_rate_limiter(impl: IRateLimiter) -> None:
    """Called by D-Immunity organ at startup to wire the concrete implementation."""
    global _registry
    _registry = impl


def get_registered_rate_limiter() -> IRateLimiter | None:
    """Returns the registered rate limiter, or None if not yet wired."""
    return _registry
