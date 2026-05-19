"""
---
Type: Test
Layer: L0
Domain: test
Status: ACTIVE
Summary: Unit tests for MCP Protocol Handler
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Mcp Protocol ≡ Test
# 内涵 ≝ {Test, Mcp, Protocol}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestMcpProtocol)}
# 功能 ⊢ {Test_Mcp, Mcp_Protocol, Protocol_Init}
# =============================================================================


from unittest.mock import MagicMock

import pytest

from organs.D_Gateway.organs.mcp_protocol_handler import (
    MCPProtocolHandler,
    MCPRequest,
    MCPResourceManager,
    MCPResponse,
    MCPToolManager,
)


class TestMCPRequest:
    """Tests for MCPRequest."""

    def test_from_dict(self):
        data = {
            "jsonrpc": "2.0",
            "method": "test/method",
            "params": {"key": "value"},
            "id": 123
        }

        request = MCPRequest.from_dict(data)

        assert request.jsonrpc == "2.0"
        assert request.method == "test/method"
        assert request.params == {"key": "value"}
        assert request.id == 123


class TestMCPResponse:
    """Tests for MCPResponse."""

    def test_success_to_dict(self):
        response = MCPResponse(id=123, result={"status": "ok"})

        data = response.to_dict()

        assert data["jsonrpc"] == "2.0"
        assert data["id"] == 123
        assert data["result"] == {"status": "ok"}
        assert "error" not in data

    def test_error_to_dict(self):
        response = MCPResponse(id=123, error={"code": -32600, "message": "Invalid"})

        data = response.to_dict()

        assert data["jsonrpc"] == "2.0"
        assert data["id"] == 123
        assert data["error"] == {"code": -32600, "message": "Invalid"}
        assert "result" not in data


class TestMCPProtocolHandler:
    """Tests for MCPProtocolHandler."""

    def test_init(self):
        handler = MCPProtocolHandler()
        assert handler._methods == {}
        assert handler._middleware == []

    def test_register_method(self):
        handler = MCPProtocolHandler()
        test_handler = MagicMock()

        handler.register_method("test/method", test_handler)

        assert "test/method" in handler._methods

    @pytest.mark.asyncio
    async def test_handle_success(self):
        handler = MCPProtocolHandler()
        test_func = MagicMock(return_value={"result": "success"})

        handler.register_method("test/method", test_func)

        response = await handler.handle({
            "jsonrpc": "2.0",
            "method": "test/method",
            "id": 1
        })

        assert response["result"] == {"result": "success"}
        assert response["id"] == 1

    @pytest.mark.asyncio
    async def test_handle_method_not_found(self):
        handler = MCPProtocolHandler()

        response = await handler.handle({
            "jsonrpc": "2.0",
            "method": "unknown/method",
            "id": 1
        })

        assert "error" in response
        assert response["error"]["code"] == MCPProtocolHandler.ERROR_METHOD_NOT_FOUND

    @pytest.mark.asyncio
    async def test_handle_invalid_jsonrpc(self):
        handler = MCPProtocolHandler()

        response = await handler.handle({
            "jsonrpc": "1.0",
            "method": "test",
            "id": 1
        })

        assert "error" in response
        assert response["error"]["code"] == MCPProtocolHandler.ERROR_INVALID_REQUEST

    @pytest.mark.asyncio
    async def test_handle_notification(self):
        handler = MCPProtocolHandler()
        test_func = MagicMock(return_value={"result": "success"})

        handler.register_method("test/notify", test_func)

        # Notification has no id
        response = await handler.handle({
            "jsonrpc": "2.0",
            "method": "test/notify"
        })

        # Notifications don't return a response
        assert response is None

    @pytest.mark.asyncio
    async def test_handle_batch(self):
        handler = MCPProtocolHandler()
        handler.register_method("test/a", MagicMock(return_value="A"))
        handler.register_method("test/b", MagicMock(return_value="B"))

        response = await handler.handle([
            {"jsonrpc": "2.0", "method": "test/a", "id": 1},
            {"jsonrpc": "2.0", "method": "test/b", "id": 2}
        ])

        assert isinstance(response, list)
        assert len(response) == 2

    @pytest.mark.asyncio
    async def test_handle_async_method(self):
        handler = MCPProtocolHandler()

        async def async_func(params, context):
            return {"async": True}

        handler.register_method("test/async", async_func)

        response = await handler.handle({
            "jsonrpc": "2.0",
            "method": "test/async",
            "id": 1
        })

        assert response["result"] == {"async": True}

    @pytest.mark.asyncio
    async def test_handle_stops_on_sync_middleware_exception(self):
        handler = MCPProtocolHandler()
        method = MagicMock(return_value={"result": "success"})

        def failing_middleware(context):
            raise RuntimeError("middleware boom")

        handler.add_middleware(failing_middleware)
        handler.register_method("test/method", method)

        response = await handler.handle({
            "jsonrpc": "2.0",
            "method": "test/method",
            "id": 1
        })

        assert response["error"]["code"] == MCPProtocolHandler.ERROR_INTERNAL_ERROR
        assert response["error"]["message"] == "middleware boom"
        method.assert_not_called()

    @pytest.mark.asyncio
    async def test_handle_stops_on_async_middleware_exception(self):
        handler = MCPProtocolHandler()
        method = MagicMock(return_value={"result": "success"})

        async def failing_middleware(context):
            raise RuntimeError("async middleware boom")

        handler.add_middleware(failing_middleware)
        handler.register_method("test/method", method)

        response = await handler.handle({
            "jsonrpc": "2.0",
            "method": "test/method",
            "id": 1
        })

        assert response["error"]["code"] == MCPProtocolHandler.ERROR_INTERNAL_ERROR
        assert response["error"]["message"] == "async middleware boom"
        method.assert_not_called()

    def test_get_capabilities(self):
        handler = MCPProtocolHandler()
        handler.register_method("method1", MagicMock())
        handler.register_method("method2", MagicMock())

        caps = handler.get_capabilities()

        assert "protocolVersion" in caps
        assert "methods" in caps
        assert "method1" in caps["methods"]
        assert "method2" in caps["methods"]


class TestMCPResourceManager:
    """Tests for MCPResourceManager."""

    def test_register_and_get_resource(self):
        manager = MCPResourceManager()

        manager.register_resource("test://resource", {
            "name": "Test Resource",
            "content": "test data"
        })

        resource = manager.get_resource("test://resource")
        assert resource["name"] == "Test Resource"

    def test_get_nonexistent_resource(self):
        manager = MCPResourceManager()

        resource = manager.get_resource("test://nonexistent")

        assert resource is None

    def test_list_resources(self):
        manager = MCPResourceManager()
        manager.register_resource("test://a", {"name": "A", "mimeType": "text/plain"})
        manager.register_resource("test://b", {"name": "B", "mimeType": "application/json"})

        resources = manager.list_resources()

        assert len(resources) == 2
        assert all("uri" in r for r in resources)


class TestMCPToolManager:
    """Tests for MCPToolManager."""

    def test_register_tool(self):
        manager = MCPToolManager()
        handler = MagicMock(return_value="result")

        manager.register_tool("test_tool", {"description": "Test"}, handler)

        assert "test_tool" in manager._tools

    @pytest.mark.asyncio
    async def test_call_tool(self):
        manager = MCPToolManager()
        handler = MagicMock(return_value="tool result")

        manager.register_tool("test_tool", {}, handler)

        result = await manager.call_tool("test_tool", {"arg": "value"})

        handler.assert_called_once_with({"arg": "value"})
        assert result == [{"type": "text", "text": "tool result"}]

    @pytest.mark.asyncio
    async def test_call_async_tool(self):
        manager = MCPToolManager()

        async def async_handler(args):
            return {"async": True}

        manager.register_tool("async_tool", {}, async_handler)

        result = await manager.call_tool("async_tool", {})

        assert result == [{"type": "text", "text": '{"async": true}'}]

    def test_list_tools(self):
        manager = MCPToolManager()
        manager.register_tool("tool1", {"description": "Tool 1"}, MagicMock())
        manager.register_tool("tool2", {"description": "Tool 2"}, MagicMock())

        tools = manager.list_tools()

        assert len(tools) == 2


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
