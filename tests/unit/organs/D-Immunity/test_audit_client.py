import pytest
import asyncio
from unittest.mock import MagicMock, patch, AsyncMock
from organs.D_Immunity.organs.audit_client import EmergencyAuditClient

@pytest.fixture
def mock_ledger():
    ledger = MagicMock()
    # Mock top experts: node-devil-1, node-devil-2
    ledger.get_top_experts.return_value = [
        {"node_id": "node-devil-1", "score": 90.0, "role": "SecurityAudit"},
        {"node_id": "node-devil-2", "score": 85.0, "role": "SecurityAudit"}
    ]
    return ledger

@pytest.fixture
def audit_client(mock_ledger):
    return EmergencyAuditClient(ledger=mock_ledger)

def test_capture_failure_payload(audit_client):
    try:
        raise ValueError("Simulated failure")
    except Exception as e:
        payload = audit_client.capture_failure(e, "print('hello')")
    
    assert payload["exception_type"] == "ValueError"
    assert "Simulated failure" in payload["traceback"]
    assert payload["code_snippet"] == "print('hello')"

@pytest.mark.asyncio
async def test_broadcast_ear(audit_client, mock_ledger):
    # Mock _send_to_expert to return True
    with patch.object(EmergencyAuditClient, "_send_to_expert", new_callable=AsyncMock) as mock_send:
        mock_send.return_value = True
        
        payload = {"error": "data"}
        success_count = await audit_client.broadcast_request(payload)
        
        assert success_count == 2
        mock_ledger.get_top_experts.assert_called_with("SecurityAudit", 3)
        assert mock_send.call_count == 2
