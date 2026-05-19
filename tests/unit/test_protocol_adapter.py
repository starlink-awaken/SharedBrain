"""
---
Type: Test
Layer: L0
Domain: test
Status: ACTIVE
Summary: Unit tests for UnifiedProtocolAdapter
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Protocol Adapter ≡ Test
# 内涵 ≝ {Test, Protocol, Adapter}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestProtocolAdapter)}
# 功能 ⊢ {Test_Protocol, Protocol_Adapter, Adapter_Init}
# =============================================================================


from unittest.mock import MagicMock

import pytest

from organs.D_Gateway.organs.unified_protocol_adapter import (
    ProtocolType,
    ProtocolVersion,
    UnifiedProtocolAdapter,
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

    def test_detect_protocol_a2a(self):
        adapter = UnifiedProtocolAdapter()
        request = {"channel": "a2a", "target_agent_id": "agent-b", "action": "message/send"}

        protocol = adapter.detect_protocol(request)

        assert protocol == ProtocolType.A2A

    def test_compatibility_matrix_contains_mainstream_runtimes(self):
        adapter = UnifiedProtocolAdapter()
        matrix = adapter.compatibility_matrix()

        assert "a2a" in matrix["protocols"]
        assert "langgraph" in matrix["runtimes"]
        assert "openai_agents_sdk" in matrix["runtimes"]
        assert matrix["version_strategy"]["policy"] == "minimum-compatibility-floor"

    def test_negotiate_runtime_honors_minimum_versions(self):
        adapter = UnifiedProtocolAdapter()

        ok = adapter.negotiate_runtime("langgraph", "0.2.1")
        not_ok = adapter.negotiate_runtime("langgraph", "0.1.9")

        assert ok["supported"] is True
        assert not_ok["supported"] is False
        assert not_ok["reason"] == "version_below_minimum"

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

    @pytest.mark.asyncio
    async def test_route_request_stops_on_sync_middleware_exception(self):
        adapter = UnifiedProtocolAdapter()
        handler = MagicMock(return_value={"status": "ok"})

        def failing_middleware(context):
            raise RuntimeError("middleware boom")

        adapter.add_middleware(failing_middleware)
        adapter.register_handler(ProtocolType.HTTP, "/test", handler)

        result = await adapter.route_request(
            {"path": "/test", "method": "GET"},
            ProtocolType.HTTP
        )

        assert result["success"] is False
        assert result["error"]["code"] == 500
        assert result["error"]["message"] == "middleware boom"
        handler.assert_not_called()

    @pytest.mark.asyncio
    async def test_route_request_stops_on_async_middleware_exception(self):
        adapter = UnifiedProtocolAdapter()
        handler = MagicMock(return_value={"status": "ok"})

        async def failing_middleware(context):
            raise RuntimeError("async middleware boom")

        adapter.add_middleware(failing_middleware)
        adapter.register_handler(ProtocolType.HTTP, "/test", handler)

        result = await adapter.route_request(
            {"path": "/test", "method": "GET"},
            ProtocolType.HTTP
        )

        assert result["success"] is False
        assert result["error"]["code"] == 500
        assert result["error"]["message"] == "async middleware boom"
        handler.assert_not_called()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
