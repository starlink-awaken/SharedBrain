from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L3
Domain: D-Gateway
Summary: 'Compatibility tests for the public extension market client facade'
Authority: organs/D-Gateway/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Extension Market Client Exports ≡ Test
# 内涵 ≝ {Test, Extension, Market, Client, Exports}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, TestExtensionMarketClientExports)}
# 功能 ⊢ {Test_Extension, Extension_Market, Market_Init}
# =============================================================================




def test_public_facade_reexports_internal_symbols():
    """The stable facade should re-export the private implementation surface."""
    import organs.D_Gateway.organs._extension_market as private_market
    import organs.D_Gateway.organs.extension_market_client as public_market

    assert public_market.ExtensionMarketClient is private_market.ExtensionMarketClient
    assert public_market.MarketExtension is private_market.MarketExtension
    assert public_market.MarketSearchResult is private_market.MarketSearchResult
    assert public_market.DownloadResult is private_market.DownloadResult
    assert public_market.get_extension_market_client is private_market.get_extension_market_client


def test_public_facade_exports_contract_and_metadata_path():
    """Public imports should remain stable and preserve metadata compatibility."""
    from organs.D_Gateway.organs import get_extension_market_client
    from organs.D_Gateway.organs.extension_market_client import (
        DownloadResult,
        ExtensionMarketClient,
        MarketExtension,
        MarketSearchResult,
    )

    expected_exports = {
        "DownloadResult",
        "ExtensionMarketClient",
        "MarketExtension",
        "MarketSearchResult",
        "get_extension_market_client",
    }

    import organs.D_Gateway.organs.extension_market_client as public_market

    assert set(public_market.__all__) == expected_exports
    assert callable(get_extension_market_client)
    assert ExtensionMarketClient is not None
    assert MarketExtension is not None
    assert MarketSearchResult is not None
    assert DownloadResult is not None

    client = get_extension_market_client()

    assert isinstance(client, ExtensionMarketClient)
    assert client.metadata_path == "organs/D-Gateway/organs/extension_market_client.py"
