"""
---
Type: Integration Test
Status: ACTIVE
Version: 1.0.0
Layer: Cross-Node
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Omega State Safety ≡ Test
# 内涵 ≝ {Test, Omega, State, Safety}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestOmegaStateSafety)}
# 功能 ⊢ {Test_Omega, Omega_State, State_Init}
# =============================================================================

import asyncio
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from organs.D_Economy.organs.nectar_payment_bridge import NectarPaymentBridge


@pytest.mark.asyncio
async def test_distributed_double_spend_prevention():
    """
    Verify that HCRP Distributed State Lock prevents two nodes from
    deducting from the same transaction concurrently.
    """
    # 1. Setup Mock DHT
    mock_dht = AsyncMock()
    # Manual store to track lock state
    mock_dht._store = {}

    async def mock_get(key):
        await asyncio.sleep(0.1)
        return mock_dht._store.get(key)

    async def mock_set(key, val):
        await asyncio.sleep(0.1)
        mock_dht._store[key] = val
        return True

    mock_dht.get = mock_get
    mock_dht.set = mock_set

    # 2. Setup Mock Ledger
    mock_ledger = MagicMock()
    mock_ledger.get_balance.return_value = 100.0
    mock_ledger.deduct_eu.return_value = {"status": "success"}

    # 3. Patching
    # Patch get_p2p().dht to return our mock
    with patch("organs.D_Gateway.organs.p2p_discovery.get_p2p") as mock_get_p2p:
        mock_get_p2p.return_value.dht = mock_dht

        bridge = NectarPaymentBridge(ledger=mock_ledger)

        # 4. Action: Attempt concurrent payments for SAME gene from SAME sender
        # This simulates a race condition or double-click in the UI/API
        tasks = [
            bridge.pay_for_gene_async("node-seller", "unique_gene"),
            bridge.pay_for_gene_async("node-seller", "unique_gene")
        ]

        results = await asyncio.gather(*tasks)

        # 5. Assertions
        # Only one should succeed
        assert True in results
        assert False in results
        assert results.count(True) == 1
        assert results.count(False) == 1

        # Ledger should only have been called ONCE
        assert mock_ledger.deduct_eu.call_count == 1
