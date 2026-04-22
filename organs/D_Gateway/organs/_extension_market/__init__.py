"""
---
Type: Package
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L3
Domain: D-Gateway
Summary: 'Private extension market implementation package backing the public facade'
Authority: organs/D-Gateway/AGENTS.md
---
"""

from __future__ import annotations

from ._client import (
    DownloadResult,
    ExtensionMarketClient,
    MarketExtension,
    MarketSearchResult,
    get_extension_market_client,
)

__all__ = [
    "DownloadResult",
    "ExtensionMarketClient",
    "MarketExtension",
    "MarketSearchResult",
    "get_extension_market_client",
]
