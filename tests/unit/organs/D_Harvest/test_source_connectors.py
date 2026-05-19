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
# Test Source Connectors ≡ Test
# 内涵 ≝ {Test, Source, Connectors}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSourceConnectors)}
# 功能 ⊢ {Test_Source, Source_Connectors, Connectors_Init}
# =============================================================================

# ---
# domain: D-Harvest
# layer: test
# status: active
# ---

import pytest

from organs.D_Harvest.sources.connectors.api import ApiSourceConfig, ApiSourceConnector
from organs.D_Harvest.sources.connectors.api import HTTPClientPool as ApiHTTPClientPool
from organs.D_Harvest.sources.connectors.web import HTTPClientPool as WebHTTPClientPool
from organs.D_Harvest.sources.connectors.web import WebSourceConfig, WebSourceConnector


class _DummyAsyncClient:
    def __init__(self) -> None:
        self.closed = False

    async def aclose(self) -> None:
        self.closed = True


@pytest.mark.asyncio
async def test_api_connector_close_drains_shared_pool() -> None:
    original_pool = ApiHTTPClientPool._pool
    dummy = _DummyAsyncClient()
    ApiHTTPClientPool._pool = {"api:test": dummy}

    try:
        connector = ApiSourceConnector(ApiSourceConfig(url="https://example.com"))
        await connector.close()
        assert dummy.closed is True
        assert ApiHTTPClientPool._pool == {}
    finally:
        ApiHTTPClientPool._pool = original_pool


@pytest.mark.asyncio
async def test_web_connector_close_drains_shared_pool() -> None:
    original_pool = WebHTTPClientPool._pool
    dummy = _DummyAsyncClient()
    WebHTTPClientPool._pool = {"web:test": dummy}

    try:
        connector = WebSourceConnector(WebSourceConfig(url="https://example.com"))
        await connector.close()
        assert dummy.closed is True
        assert WebHTTPClientPool._pool == {}
    finally:
        WebHTTPClientPool._pool = original_pool
