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
# Test Audit Client ≡ Test
# 内涵 ≝ {Test, Audit, Client}
# 外延 ≝ {e | e ∈ D-Immunity ∧ implements(e, TestAuditClient)}
# 功能 ⊢ {Test_Audit, Audit_Client, Client_Init}
# =============================================================================

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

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
    except Exception as e:  # noqa: BLE001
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

@pytest.mark.asyncio
async def test_apply_fix(mock_ledger):
    with patch("organs.D_Immunity.organs.audit_client.HotLoader") as mock_hot_loader:
        mock_loader_instance = mock_hot_loader.return_value
        mock_loader_instance.safe_reload = AsyncMock(return_value=MagicMock())

        # Initialize client AFTER patching HotLoader
        client = EmergencyAuditClient(ledger=mock_ledger)

        fix_package = {
            "module_name": "organs.D_Memory.organs.fact_graph",
            "patch_code": "def new_func(): pass",
            "confidence": 0.95
        }

        # Mock file writing and module spec
        with patch("builtins.open", MagicMock()), \
             patch("importlib.util.find_spec") as mock_find:
            mock_find.return_value = MagicMock(origin="fake_path.py")
            success = await client.apply_fix(fix_package)

        assert success is True
        assert mock_loader_instance.safe_reload.called
