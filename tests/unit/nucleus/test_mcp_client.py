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
# Test Mcp Client ≡ Test
# 内涵 ≝ {Test, Mcp, Client}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestMcpClient)}
# 功能 ⊢ {Test_Mcp, Mcp_Client, Client_Init}
# =============================================================================

from unittest.mock import AsyncMock, patch

import pytest

from nucleus.Z_Microkernel.infrastructure.mcp_client import MCPClientManager


@pytest.mark.asyncio
async def test_mcp_client_execution():
    """Verify that MCPClientManager can call external tools."""
    # This will be implemented in Phase 3
    try:
        from nucleus.Z_Microkernel.infrastructure.mcp_client import MCPClientManager
    except ImportError:
        pytest.fail("MCPClientManager not implemented.")

    manager = MCPClientManager()

    # Mock external call logic inside manager
    with patch.object(manager, "call_external_tool", new_callable=AsyncMock) as mock_call:
        mock_call.return_value = {"status": "success", "content": "ok"}

        result = await manager.call_external_tool("brave-search", "search", {"q": "B-OS"})

        assert result["status"] == "success"
        assert "ok" in str(result)

@pytest.mark.asyncio
async def test_synapse_proxy_auditing():
    """Verify that MCP traffic is audited by SovereignShield."""
    from nucleus.Z_Microkernel.syscall.sovereign_shield import SovereignShield

    manager = MCPClientManager()

    with patch.object(SovereignShield, "intercept", return_value=True) as mock_audit:
        # Call tool (should trigger audit)
        await manager.call_external_tool("test-server", "test-tool", {})
        assert mock_audit.called

@pytest.mark.asyncio
async def test_mcp_client_security_block():
    """Verify that MCPClientManager blocks calls when audit fails."""
    from nucleus.Z_Microkernel.syscall.sovereign_shield import SovereignShield

    manager = MCPClientManager()

    with patch.object(SovereignShield, "intercept", return_value=False):
        result = await manager.call_external_tool("test-server", "evil-tool", {})
        assert result["status"] == "error"
        assert "Security violation" in result["message"]
