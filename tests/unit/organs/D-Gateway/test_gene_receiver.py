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
# Test Gene Receiver ≡ Test
# 内涵 ≝ {Test, Gene, Receiver}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, TestGeneReceiver)}
# 功能 ⊢ {Test_Gene, Gene_Receiver, Receiver_Init}
# =============================================================================

from unittest.mock import AsyncMock, MagicMock

import pytest

from nucleus.Z_Core.L0_Genome.gene_package import GenePackage
from organs.D_Gateway.organs.gene_receiver import GeneReceiver


@pytest.fixture
def mock_ledger():
    ledger = MagicMock()
    return ledger

@pytest.fixture
def receiver(mock_ledger):
    return GeneReceiver(ledger=mock_ledger)

@pytest.mark.asyncio
async def test_receive_high_trust_gene(receiver, mock_ledger):
    """Verify that high trust genes are auto-loaded."""
    # 1. Setup
    pkg = GenePackage(source_code="class HighTrust: pass", metadata={})
    data = pkg.serialize()
    mock_ledger.get_score.return_value = 0.9 # High trust

    # 2. Mock processing
    receiver._auto_load = AsyncMock(return_value=True)

    # 3. Action
    result = await receiver.handle_incoming_package("node-alpha", data)

    # 4. Assert
    assert result == "auto_loaded"
    receiver._auto_load.assert_called_once()

@pytest.mark.asyncio
async def test_receive_medium_trust_gene(receiver, mock_ledger):
    """Verify that medium trust genes are sent to deliberation."""
    pkg = GenePackage(source_code="class MedTrust: pass", metadata={})
    data = pkg.serialize()
    mock_ledger.get_score.return_value = 0.7 # Above 0.6, below 0.8

    receiver._submit_to_deliberation = AsyncMock(return_value=True)

    result = await receiver.handle_incoming_package("node-beta", data)

    assert result == "submitted_to_committee"
    receiver._submit_to_deliberation.assert_called_once()

@pytest.mark.asyncio
async def test_receive_low_trust_gene(receiver, mock_ledger):
    """Verify that low trust genes are dropped."""
    pkg = GenePackage(source_code="class LowTrust: pass", metadata={})
    data = pkg.serialize()
    mock_ledger.get_score.return_value = 0.5 # Below 0.6 floor

    result = await receiver.handle_incoming_package("node-gamma", data)

    assert result == "dropped"

@pytest.mark.asyncio
async def test_receive_corrupted_package(receiver):
    """Verify that corrupted data raises error or is dropped."""
    data = b"not-a-valid-package"

    with pytest.raises(ValueError, match="Failed to deserialize"):
        await receiver.handle_incoming_package("node-delta", data)
