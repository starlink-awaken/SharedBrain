"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L0/L3 Integration
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Gene Exchange Flow ≡ Test
# 内涵 ≝ {Test, Gene, Exchange, Flow}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestGeneExchangeFlow)}
# 功能 ⊢ {Test_Gene, Gene_Exchange, Exchange_Init}
# =============================================================================

from unittest.mock import AsyncMock, MagicMock

import pytest

from nucleus.Z_Core.L0_Genome.gene_package import GenePackage
from organs.D_Gateway.organs.gene_gossip import GeneGossipTransmitter


@pytest.mark.asyncio
async def test_end_to_end_gene_exchange_flow():
    """
    Verify the flow:
    1. Create package.
    2. Serialize.
    3. Broadcast via transmitter.
    """
    # 1. Setup
    source = "def swarm_skill(): return 'evolved'"
    meta = {"utility": 0.99}
    package = GenePackage(source_code=source, metadata=meta)

    # 2. Mock Ledger & DHT
    mock_ledger = MagicMock()
    mock_ledger.get_score.return_value = 0.95 # All neighbors are trusted

    mock_dht = AsyncMock()
    mock_dht.get_neighbors.return_value = ["peer-1", "peer-2"]

    # 3. Initialize Transmitter
    transmitter = GeneGossipTransmitter(ledger=mock_ledger, dht=mock_dht)

    # Mock actual send
    transmitter._send_to_peer = AsyncMock(return_value=True)

    # 4. Action: Broadcast
    success_count = await transmitter.broadcast_gene(package)

    # 5. Assertions
    assert success_count == 2
    assert transmitter._send_to_peer.call_count == 2

    # Verify the package passed to _send_to_peer is intact
    args, _ = transmitter._send_to_peer.call_args
    sent_package = args[1]
    assert sent_package.checksum == package.checksum
    assert sent_package.source_code == source
