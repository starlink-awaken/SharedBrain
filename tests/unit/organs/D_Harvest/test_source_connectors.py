# ---
# domain: D-Harvest
# layer: test
# status: active
# ---
from __future__ import annotations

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
