"""
---
Type: Test
Layer: L0
Domain: test
Status: ACTIVE
Summary: Unit tests for UnifiedProtocolAdapter
---
"""

import asyncio
import pytest
from unittest.mock import MagicMock, AsyncMock

from organs.D_Gateway.organs.unified_protocol_adapter import (
    UnifiedProtocolAdapter,
    ProtocolType,
    ProtocolVersion,
)


class TestProtocolVersion:
    """Tests for ProtocolVersion."""
    
    def test_str_representation(self):
        version = ProtocolVersion(1, 2, 3)
        assert str(version) == "1.2.3"
    
    def test_version_comparison(self):
        v1 = ProtocolVersion(1, 0, 0)
        v2 = ProtocolVersion(1, 1, 0)
        v3 = ProtocolVersion(2, 0, 0)
        
        assert v2 >= v1
        assert v3 >= v2
        assert v3 >= v1


class TestUnifiedProtocolAdapter:
    """Tests for UnifiedProtocolAdapter."""
    
    def test_init(self):
        adapter = UnifiedProtocolAdapter()
        assert ProtocolType.MCP in adapter._handlers
        assert ProtocolType.HTTP in adapter._handlers
        assert ProtocolType.WEBSOCKET in adapter._handlers
    
    def test_register_handler(self):
        adapter = UnifiedProtocolAdapter()
        handler = MagicMock()
        
        adapter.register_handler(ProtocolType.HTTP, "/test", handler)
        
        assert "/test:1.0.0" in adapter._handlers[ProtocolType.HTTP]
    
    def test_detect_protocol_mcp(self):
        adapter = UnifiedProtocolAdapter()
        request = {"jsonrpc": "2.0", "method": "test"}
        
        protocol = adapter.detect_protocol(request)
        
        assert protocol == ProtocolType.MCP
    
    def test_detect_protocol_http(self):
        adapter = UnifiedProtocolAdapter()
        request = {"headers": {}, "method": "GET", "path": "/"}
        
        protocol = adapter.detect_protocol(request)
        
        assert protocol == ProtocolType.HTTP
    
    def test_detect_protocol_default(self):
        adapter = UnifiedProtocolAdapter()
        request = {"unknown": "data"}
        
        protocol = adapter.detect_protocol(request)
        
        # Default to HTTP
        assert protocol == ProtocolType.HTTP
    
    @pytest.mark.asyncio
    async def test_route_request_success(self):
        adapter = UnifiedProtocolAdapter()
        handler = MagicMock(return_value={"status": "ok"})
        
        adapter.register_handler(ProtocolType.HTTP, "/test", handler)
        
        result = await adapter.route_request(
            {"path": "/test", "method": "GET"},
            ProtocolType.HTTP
        )
        
        assert result["success"] is True
        assert result["data"]["status"] == "ok"
    
    @pytest.mark.asyncio
    async def test_route_request_not_found(self):
        adapter = UnifiedProtocolAdapter()
        
        result = await adapter.route_request(
            {"path": "/unknown", "method": "GET"},
            ProtocolType.HTTP
        )
        
        assert result["success"] is False
        assert result["error"]["code"] == 404
    
    @pytest.mark.asyncio
    async def test_route_request_async_handler(self):
        adapter = UnifiedProtocolAdapter()
        
        async def async_handler(request):
            return {"async": True}
        
        adapter.register_handler(ProtocolType.HTTP, "/async", async_handler)
        
        result = await adapter.route_request(
            {"path": "/async", "method": "GET"},
            ProtocolType.HTTP
        )
        
        assert result["success"] is True
        assert result["data"]["async"] is True


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
