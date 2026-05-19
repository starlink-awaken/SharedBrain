from __future__ import annotations

"""
---
Type: Infrastructure
Layer: L1
Domain: Z-Microkernel
Status: ACTIVE
Version: 1.0.0
Summary: MarketConfig facade for L2 organs
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Market Config Facade ≡ Module
# 内涵 ≝ {Market, Config, Facade}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, MarketConfigFacade)}
# 功能 ⊢ {Market_Config, Config_Facade, Facade_Init}
# =============================================================================



import logging
from dataclasses import dataclass
from typing import Any, Protocol, runtime_checkable

logger = logging.getLogger(__name__)


@runtime_checkable
class MarketConfigLike(Protocol):
    epsilon: float
    weight_reputation: float
    weight_price: float
    weight_capability: float
    reputation_floor: float

    def to_dict(self) -> dict[str, Any]:
        """Export the market configuration."""
        ...


@dataclass
class DefaultMarketConfig:
    epsilon: float = 0.05
    weight_reputation: float = 0.5
    weight_price: float = 0.3
    weight_capability: float = 0.2
    reputation_floor: float = 0.4

    def to_dict(self) -> dict[str, Any]:
        return {
            "epsilon": self.epsilon,
            "weight_reputation": self.weight_reputation,
            "weight_price": self.weight_price,
            "weight_capability": self.weight_capability,
            "reputation_floor": self.reputation_floor,
        }


def get_market_config() -> MarketConfigLike:
    """Load MarketConfig lazily through a microkernel-safe facade."""
    try:
        from nucleus.Z_Core.L0_Genome.market_config import (
            get_market_config as load_market_config,
        )

        return load_market_config()
    except (AttributeError, ImportError, OSError, RuntimeError, ValueError) as exc:
        logger.warning("MarketConfig unavailable, using defaults: %s", exc)
        return DefaultMarketConfig()
