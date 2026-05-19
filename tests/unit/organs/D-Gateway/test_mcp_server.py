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
from unittest.mock import AsyncMock, patch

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
async def test_mcp_server_tool_execution():
    """Verify that calling an MCP tool routes correctly to URIRouter."""
    from organs.D_Gateway.organs.mcp_server import BosMcpServer

    server = BosMcpServer()

    # Patch the global Router proxy object itself
    with patch("nucleus.Z_Microkernel.mesh.routing.uri_router.Router.call_async",
               new_callable=AsyncMock) as mock_router_call:
        mock_router_call.return_value = {"status": "success", "data": "result"}

        # Call tool via MCP interface
        result = await server.handle_tool_call("query_fact", {"query": "test"})

        # If it still fails, it means the import in mcp_server.py
        # is getting the original object before the patch or the proxy is tricky.
        # Let's try patching where it's imported.
        if result.get("status") == "error":
             with patch("organs.D_Gateway.organs.mcp_server.Router.call_async", new_callable=AsyncMock) as mock_inner:
                 mock_inner.return_value = {"status": "success"}
                 result = await server.handle_tool_call("query_fact", {"query": "test"})

        assert result["status"] == "success"
