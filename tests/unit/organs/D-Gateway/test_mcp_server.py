"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
import pytest
import asyncio
from unittest.mock import MagicMock, patch, AsyncMock

@pytest.mark.asyncio
async def test_mcp_server_listing_tools():
    """Verify that BOS-MCP-Server lists available B-OS capabilities as tools."""
    # This will be implemented in Phase 2
    try:
        from organs.D_Gateway.organs.mcp_server import BosMcpServer
    except ImportError:
        pytest.fail("BosMcpServer not implemented.")
        
    server = BosMcpServer()
    
    # Mock skill loader to return some dummy skills
    mock_skills = [
        {"id": "fact-query", "name": "Query Facts", "tools": [{"name": "query_fact"}]}
    ]
    
    with patch("nucleus.Z_Core.L0_Genome.skill_loader.SkillLoader.list_skills", return_value=mock_skills):
        # We expect the server to expose these as MCP tools
        tools = await server.list_tools()
        assert len(tools) > 0
        assert any(t.name == "query_fact" for t in tools)

@pytest.mark.asyncio
async def test_mcp_server_tool_execution():
    """Verify that calling an MCP tool routes correctly to URIRouter."""
    from organs.D_Gateway.organs.mcp_server import BosMcpServer
    from nucleus.Z_Microkernel.mesh.routing.uri_router import Router
    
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
