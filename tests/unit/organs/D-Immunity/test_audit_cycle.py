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
# Test Audit Cycle ≡ Test
# 内涵 ≝ {Test, Audit, Cycle}
# 外延 ≝ {e | e ∈ D-Immunity ∧ implements(e, TestAuditCycle)}
# 功能 ⊢ {Test_Audit, Audit_Cycle, Cycle_Init}
# =============================================================================

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from organs.D_Immunity.organs.audit_client import EmergencyAuditClient
from organs.D_Immunity.organs.audit_server import EmergencyAuditServer


@pytest.mark.asyncio
async def test_audit_cycle_integration():
    # Setup Server with Mock Gateway
    mock_gateway = AsyncMock()
    mock_gateway.generate.return_value = "FIX: Add null check."
    server = EmergencyAuditServer(gateway=mock_gateway)

    # Setup Client with Mock Ledger
    mock_ledger = MagicMock()
    mock_ledger.get_top_experts.return_value = [{"node_id": "expert-1", "score": 90.0, "role": "SecurityAudit"}]
    client = EmergencyAuditClient(ledger=mock_ledger)

    # Simulate Failure and EAR broadcast
    try:
        raise RuntimeError("Crash!")
    except Exception as e:  # noqa: BLE001
        payload = client.capture_failure(e, "failing_code()")

    # In this test, we manually pipe the client broadcast to the server handle_request
    # mocking the transport layer
    with patch.object(EmergencyAuditClient, "_send_to_expert", new_callable=AsyncMock) as mock_send:
        # Instead of real send, we call server.handle_request and return True on success
        async def mock_transport(node_id, p):
            res = await server.handle_request(p)
            return res is not None

        mock_send.side_effect = mock_transport

        success_count = await client.broadcast_request(payload)

        assert success_count == 1
        assert mock_gateway.generate.called

        # Verify result content from the mocked transport return
        result = await server.handle_request(payload)
        assert "FIX: Add null check." in result["rca_report"]
