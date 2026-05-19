"""
---
Type: Integration Test
Status: ACTIVE
Version: 1.0.0
Layer: Cross-Domain Integration (Gateway/Economy)
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Gene Monetization ≡ Test
# 内涵 ≝ {Test, Gene, Monetization}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestGeneMonetization)}
# 功能 ⊢ {Test_Gene, Gene_Monetization, Monetization_Init}
# =============================================================================

from unittest.mock import MagicMock, patch

import pytest

from nucleus.Z_Core.L0_Genome.gene_package import GenePackage
from organs.D_Economy.organs.energy_ledger import EnergyLedger
from organs.D_Gateway.organs.gene_receiver import GeneReceiver


@pytest.mark.asyncio
async def test_gene_monetization_integration(tmp_path):
    """Verify that auto-load triggers Nectar payment."""
    # 1. Setup Ledger
    ledger = EnergyLedger(db_path=":memory:")
    ledger.initialize(initial_balance=500.0, force=True)

    # 2. Setup Receiver with the real ledger (via mock injection or dependency)
    receiver = GeneReceiver()
    mock_rep_ledger = MagicMock()
    mock_rep_ledger.get_score.return_value = 0.95 # High trust
    receiver._ledger = mock_rep_ledger

    # 3. Create Package
    pkg = GenePackage(source_code="class PaidGene: pass", metadata={"name": "ValuableGene"})
    data = pkg.serialize()

    # 4. Patch HotLoader and PathResolver
    with patch("nucleus.Z_Microkernel.infrastructure.hot_loader.HotLoader.safe_reload", return_value=True), \
         patch("nucleus.Z_Core.L0_Genome.path_resolver.PathResolver.get_root", return_value=str(tmp_path)), \
         patch("organs.D_Economy.organs.nectar_payment_bridge.get_ledger", return_value=ledger):

        # 5. Action
        result = await receiver.handle_incoming_package("node-seller", data)

        # 6. Assertions
        assert result == "auto_loaded"

        # Verify Balances
        balances = ledger.get_all_balances()
        # @System paid 10.0 (default amount)
        assert balances["@System"] == 490.0
        # node-seller received 10.0
        assert balances["node-seller"] == 500.0 # 490 + 10 = 500 (Global balance remains 500)
        # Note: In our NectarPaymentBridge implementation, it adds to global balance after local deduction.
        # Record 1 (@Prime): 500
        # Record 2 (@System): 500 - 10 = 490
        # Record 3 (node-seller): 490 + 10 = 500
        assert ledger.get_balance() == 500.0
