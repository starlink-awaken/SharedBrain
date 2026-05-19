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
# Test Nectar Payment Bridge Locked ≡ Test
# 内涵 ≝ {Test, Nectar, Payment, Bridge, Locked}
# 外延 ≝ {e | e ∈ D-Economy ∧ implements(e, TestNectarPaymentBridgeLocked)}
# 功能 ⊢ {Test_Nectar, Nectar_Payment, Payment_Init}
# =============================================================================

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from organs.D_Economy.organs.nectar_payment_bridge import NectarPaymentBridge


@pytest.fixture
def mock_ledger():
    ledger = MagicMock()
    ledger.deduct_eu.return_value = {"status": "success"}
    ledger.get_balance.return_value = 100.0
    return ledger

@pytest.fixture
def mock_lock():
    with patch("organs.D_Gateway.organs.state_lock.DHTStateLock") as mock:
        mock.return_value.acquire = AsyncMock(return_value=True)
        mock.return_value.release = AsyncMock()
        yield mock.return_value

@pytest.mark.asyncio
async def test_payment_acquires_lock(mock_ledger, mock_lock):
    """Verify that payment flow acquires and releases distributed lock."""
    bridge = NectarPaymentBridge(ledger=mock_ledger)

    # We need to make pay_for_gene async if it's going to wait for a lock
    # Actually, the spec says "Update NectarPaymentBridge to enforce a distributed lock"
    # Distributed locks are usually async operations.

    success = await bridge.pay_for_gene_async("node-seller", "awesome_gene")

    assert success is True
    mock_lock.acquire.assert_called_once()
    mock_lock.release.assert_called_once()

@pytest.mark.asyncio
async def test_payment_fails_if_lock_held(mock_ledger, mock_lock):
    """Verify that payment fails if lock cannot be acquired."""
    bridge = NectarPaymentBridge(ledger=mock_ledger)
    mock_lock.acquire.return_value = False # Lock held by someone else

    success = await bridge.pay_for_gene_async("node-seller", "awesome_gene")
    assert success is False
    # Should not have deducted EU
    mock_ledger.deduct_eu.assert_not_called()
