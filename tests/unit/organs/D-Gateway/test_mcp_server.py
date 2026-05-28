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
# Test Mcp Server ≡ Test
# 内涵 ≝ {Test, Mcp, Server}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, TestMcpServer)}
# 功能 ⊢ {Test_Mcp, Mcp_Server, Server_Init}
# =============================================================================

import json
from pathlib import Path
from unittest.mock import AsyncMock

import pytest


@pytest.mark.asyncio
async def test_mcp_server_listing_tools(tmp_path: Path):
    """Verify that BOS-MCP-Server lists available B-OS capabilities as tools."""
    try:
        from organs.D_Gateway.organs.mcp_server import BosMcpServer
    except ImportError:
        pytest.fail("BosMcpServer not implemented.")

    config_dir = tmp_path / "skills"
    config_dir.mkdir()
    (config_dir / "fact-query.json").write_text(
        json.dumps(
            {
                "id": "fact-query",
                "name": "Query Facts",
                "tools": [
                    {
                        "name": "query_fact",
                        "description": "Query facts",
                        "parameters": {
                            "type": "object",
                            "properties": {"query": {"type": "string"}},
                        },
                    }
                ],
            }
        ),
        encoding="utf-8",
    )

    server = BosMcpServer()
    server._path_resolver = type(
        "_ResolverStub",
        (),
        {"resolve": staticmethod(lambda _path: config_dir)},
    )()

    tools = await server.list_tools()

    assert len(tools) > 0
    assert any(t.name == "query_fact" for t in tools)

@pytest.mark.asyncio
async def test_mcp_server_tool_execution_uses_registry_dispatch(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import organs.D_Gateway.organs.mcp_server as mcp_server
    from organs.D_Gateway.organs.mcp_server import BosMcpServer
    from organs.D_Gateway.organs.mcp_tools import ToolContext

    server = BosMcpServer()
    seen: dict[str, object] = {}

    class FakeRegistry:
        def get(self, name: str) -> object | None:
            return object() if name == "query_fact" else None

        def dispatch(
            self, method: str, params: dict[str, object], ctx: ToolContext
        ) -> dict[str, object]:
            seen["method"] = method
            seen["params"] = params
            seen["ctx"] = ctx
            return {"status": "success", "data": "registry-result"}

    monkeypatch.setattr(mcp_server, "build_default_registry", lambda: FakeRegistry())
    router_call = AsyncMock(
        side_effect=AssertionError("Router.call_async must not be used for registry hits")
    )
    monkeypatch.setattr(
        "nucleus.Z_Microkernel.mesh.routing.uri_router.Router.call_async",
        router_call,
    )

    result = await server.handle_tool_call("query_fact", {"query": "test"})

    assert result == {"status": "success", "data": "registry-result"}
    assert seen["method"] == "query_fact"
    assert seen["params"] == {"query": "test"}
    assert isinstance(seen["ctx"], ToolContext)
    router_call.assert_not_awaited()


@pytest.mark.asyncio
async def test_mcp_server_unknown_tool_returns_structured_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import organs.D_Gateway.organs.mcp_server as mcp_server
    from organs.D_Gateway.organs.mcp_server import BosMcpServer

    class EmptyRegistry:
        def get(self, name: str) -> object | None:
            return None

    monkeypatch.setattr(mcp_server, "build_default_registry", lambda: EmptyRegistry())
    router_call = AsyncMock(
        side_effect=AssertionError(
            "unknown tools must not fall back to Router.call_async"
        )
    )
    monkeypatch.setattr(
        "nucleus.Z_Microkernel.mesh.routing.uri_router.Router.call_async",
        router_call,
    )

    result = await BosMcpServer().handle_tool_call("missing/tool", {})

    assert result == {
        "status": "error",
        "code": "unknown_tool",
        "message": "Unknown MCP tool: missing/tool",
        "detail": {"tool": "missing/tool"},
    }
    router_call.assert_not_awaited()


@pytest.mark.asyncio
async def test_mcp_server_param_error_returns_structured_invalid_params(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import organs.D_Gateway.organs.mcp_server as mcp_server
    from organs.D_Gateway.organs.mcp_server import BosMcpServer
    from organs.D_Gateway.organs.mcp_tools import _ParamError

    class ParamErrorRegistry:
        def get(self, name: str) -> object | None:
            return object()

        def dispatch(
            self, method: str, params: dict[str, object], ctx: object
        ) -> dict[str, object]:
            raise _ParamError("Missing required parameter: 'query'")

    monkeypatch.setattr(mcp_server, "build_default_registry", lambda: ParamErrorRegistry())

    result = await BosMcpServer().handle_tool_call("query_fact", {})

    assert result == {
        "status": "error",
        "code": "invalid_params",
        "message": "Missing required parameter: 'query'",
        "detail": {"tool": "query_fact"},
    }


@pytest.mark.asyncio
async def test_mcp_server_runtime_failure_returns_structured_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import organs.D_Gateway.organs.mcp_server as mcp_server
    from organs.D_Gateway.organs.mcp_server import BosMcpServer

    class ExplodingRegistry:
        def get(self, name: str) -> object | None:
            return object()

        def dispatch(
            self, method: str, params: dict[str, object], ctx: object
        ) -> dict[str, object]:
            raise RuntimeError("boom")

    monkeypatch.setattr(mcp_server, "build_default_registry", lambda: ExplodingRegistry())

    result = await BosMcpServer().handle_tool_call("query_fact", {"query": "test"})

    assert result == {
        "status": "error",
        "code": "tool_execution_failed",
        "message": "MCP tool 'query_fact' failed",
        "detail": {"tool": "query_fact", "error": "boom"},
    }
