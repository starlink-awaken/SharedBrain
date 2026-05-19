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
# Test Gene Gossip ≡ Test
# 内涵 ≝ {Test, Gene, Gossip}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, TestGeneGossip)}
# 功能 ⊢ {Test_Gene, Gene_Gossip, Gossip_Init}
# =============================================================================

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from nucleus.Z_Core.L0_Genome.gene_package import GenePackage
from organs.D_Gateway.organs.gene_gossip import GeneGossipTransmitter


@pytest.fixture
def mock_ledger():
    ledger = MagicMock()
    # Node alpha has high reputation
    ledger.get_score.side_effect = lambda node_id: 0.9 if node_id == "node-alpha" else 0.1
    return ledger

@pytest.fixture
def mock_dht():
    dht = AsyncMock()
    # Returns list of neighboring node IDs
    dht.get_neighbors.return_value = ["node-alpha", "node-bad"]
    return dht

@pytest.mark.asyncio
async def test_gossip_broadcast_logic(mock_ledger, mock_dht):
    """Verify that genes are only sent to high-reputation nodes."""
    transmitter = GeneGossipTransmitter(ledger=mock_ledger, dht=mock_dht)
    package = GenePackage(source_code="print(1)", metadata={})

    # Mock the actual P2P sending method
    transmitter._send_to_peer = AsyncMock(return_value=True)

    await transmitter.broadcast_gene(package)

    # Should only call _send_to_peer for node-alpha
    transmitter._send_to_peer.assert_called_once()
    args, _ = transmitter._send_to_peer.call_args
    assert args[0] == "node-alpha"
    assert args[1] == package

@pytest.mark.asyncio
async def test_gossip_reputation_threshold(mock_ledger, mock_dht):
    """Verify reputation threshold filtering."""
    transmitter = GeneGossipTransmitter(ledger=mock_ledger, dht=mock_dht, min_reputation=0.8)
    package = GenePackage(source_code="print(1)", metadata={})
    transmitter._send_to_peer = AsyncMock(return_value=True)

    # Reset side_effect and set return_value
    mock_ledger.get_score.side_effect = None
    mock_ledger.get_score.return_value = 0.7

    await transmitter.broadcast_gene(package)

    # Should NOT call _send_to_peer
    transmitter._send_to_peer.assert_not_called()

@pytest.mark.asyncio
async def test_gossip_send_error(mock_ledger, mock_dht):
    """Verify that transmission errors are handled."""
    transmitter = GeneGossipTransmitter(ledger=mock_ledger, dht=mock_dht)
    package = GenePackage(source_code="print(1)", metadata={})

    # Mock failure
    with patch.object(transmitter, "_send_to_peer", AsyncMock(side_effect=Exception("Network error"))):
        success_count = await transmitter.broadcast_gene(package)
        assert success_count == 0
