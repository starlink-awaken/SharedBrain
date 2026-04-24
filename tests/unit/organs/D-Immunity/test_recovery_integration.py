import pytest
from unittest.mock import MagicMock, patch, AsyncMock
from organs.D_Immunity.organs.audit_client import EmergencyAuditClient
from organs.D_Immunity.organs.organ_quarantine import OrganQuarantine

@pytest.fixture
def mock_ledger():
    return MagicMock()

@pytest.fixture
def mock_quarantine():
    return MagicMock(spec=OrganQuarantine)

@pytest.mark.asyncio
async def test_remediate_high_confidence(mock_ledger, mock_quarantine):
    with patch("organs.D_Immunity.organs.audit_client.HotLoader") as mock_hot:
        client = EmergencyAuditClient(ledger=mock_ledger)
        client._quarantine = mock_quarantine
        
        fix = {
            "module_name": "organs.test",
            "patch_code": "pass",
            "confidence": 0.95
        }
        
        with patch.object(client, "apply_fix", new_callable=AsyncMock) as mock_apply:
            mock_apply.return_value = True
            await client.remediate(fix)
            
            assert mock_apply.called
            assert not mock_quarantine.quarantine.called

@pytest.mark.asyncio
async def test_remediate_low_confidence_quarantine(mock_ledger, mock_quarantine):
    client = EmergencyAuditClient(ledger=mock_ledger)
    client._quarantine = mock_quarantine
    
    fix = {
        "module_name": "organs.broken",
        "patch_code": "pass",
        "confidence": 0.70
    }
    
    with patch.object(client, "apply_fix", new_callable=AsyncMock) as mock_apply:
        await client.remediate(fix)
        
        assert not mock_apply.called
        mock_quarantine.quarantine.assert_called_with("organs.broken", reason="Low confidence fix (0.70)")
