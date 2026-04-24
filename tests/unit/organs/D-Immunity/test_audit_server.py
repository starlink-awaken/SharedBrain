import pytest
from unittest.mock import MagicMock, AsyncMock
from organs.D_Immunity.organs.audit_server import EmergencyAuditServer

@pytest.fixture
def mock_gateway():
    gateway = AsyncMock()
    # Mock LLM response for RCA
    gateway.generate.return_value = "Suspected root cause: Null pointer exception in line 42."
    return gateway

@pytest.fixture
def audit_server(mock_gateway):
    return EmergencyAuditServer(gateway=mock_gateway)

@pytest.mark.asyncio
async def test_handle_ear(audit_server, mock_gateway):
    payload = {
        "exception_type": "ValueError",
        "traceback": "Traceback info...",
        "code_snippet": "def failing_func(): pass"
    }
    
    report = await audit_server.handle_request(payload)
    
    assert "ValueError" in report["rca_report"]
    assert "Suspected root cause" in report["rca_report"]
    assert report["status"] == "analyzed"
    assert mock_gateway.generate.called
