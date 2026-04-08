"""
---
Type: Infrastructure
Layer: L1
Domain: Z-Microkernel
Status: ACTIVE
Version: 1.0.0
Summary: MarketConfig facade for L2 organs
---

Provides a clean interface for Organs to access market configuration
without direct imports from nucleus.Z_Core.
"""

from __future__ import annotations

from typing import Any


class MarketConfigFacade:
    """Facade for market configuration access."""

    _instance: MarketConfigFacade | None = None

    def __new__(cls) -> MarketConfigFacade:
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def get(self) -> Any:
        """Return the canonical market configuration singleton."""
        from nucleus.Z_Core.L0_Genome.market_config import (
            get_market_config as load_market_config,
        )

        return load_market_config()


def get_market_config() -> Any:
    """Return the canonical market configuration via the microkernel facade."""
    return MarketConfigFacade().get()
