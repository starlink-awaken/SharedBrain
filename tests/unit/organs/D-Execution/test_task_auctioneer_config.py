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
# Test Task Auctioneer Config ≡ Test
# 内涵 ≝ {Test, Task, Auctioneer, Config}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestTaskAuctioneerConfig)}
# 功能 ⊢ {Test_Task, Task_Auctioneer, Auctioneer_Init}
# =============================================================================

from unittest.mock import MagicMock, patch

from nucleus.Z_Core.L0_Genome.market_config import MarketConfig
from organs.D_Execution.organs.auctioneer import TaskAuctioneer


def test_auctioneer_uses_market_config():
    """Verify that TaskAuctioneer uses values from MarketConfig."""
    mock_params = {
        "epsilon": 0.2, # 20% randomness
        "weight_reputation": 0.1,
        "weight_price": 0.8, # Price dominant
        "weight_capability": 0.1,
        "reputation_floor": 0.5
    }

    with patch("nucleus.Z_Core.L0_Genome.market_config.get_market_config") as mock_get:
        mock_config = MagicMock(spec=MarketConfig)
        # Setup mock_config to have these attributes
        for k, v in mock_params.items():
            setattr(mock_config, k, v)
        mock_get.return_value = mock_config

        auctioneer = TaskAuctioneer()

        # Test winner selection with price dominance
        bids = [
            {"node_id": "rich-high-rep", "reputation": 0.9, "bid_price": 100.0, "capability_match": 1.0},
            {"node_id": "poor-low-rep", "reputation": 0.6, "bid_price": 10.0, "capability_match": 1.0},
        ]

        # In standard weighted path (95%), poor-low-rep should win due to 0.8 price weight
        # Alpha Score: (0.9 * 0.1) + (1/100 * 0.8) + (1.0 * 0.1) = 0.09 + 0.008 + 0.1 = 0.198
        # Beta Score: (0.6 * 0.1) + (1/10 * 0.8) + (1.0 * 0.1) = 0.06 + 0.08 + 0.1 = 0.24

        with patch("random.random", return_value=0.5): # Standard path
            winner = auctioneer.select_winner(bids)
            assert winner["node_id"] == "poor-low-rep"
