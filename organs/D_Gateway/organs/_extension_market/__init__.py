from __future__ import annotations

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
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================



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
