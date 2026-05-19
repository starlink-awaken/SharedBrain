"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L0
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Market Config Reload ≡ Test
# 内涵 ≝ {Test, Market, Config, Reload}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestMarketConfigReload)}
# 功能 ⊢ {Test_Market, Market_Config, Config_Init}
# =============================================================================

import json

from nucleus.Z_Core.L0_Genome.market_config import MarketConfig
from organs.D_Execution.organs.auctioneer import TaskAuctioneer


def test_config_reload_affects_auction(tmp_path):
    """Verify that updating the config file changes selection results."""
    config_file = tmp_path / "market_params.json"

    # 1. Start with Reputation Dominant (Rep weight 0.9, Price 0.1)
    params1 = {
        "epsilon": 0.0, # Disable randomness for deterministic test
        "weight_reputation": 0.9,
        "weight_price": 0.1,
        "weight_capability": 0.0,
        "reputation_floor": 0.0
    }
    config_file.write_text(json.dumps(params1))

    config = MarketConfig(config_path=str(config_file))
    # We need to manually inject this config into the auctioneer for the test
    auctioneer = TaskAuctioneer()
    auctioneer._config = config
    auctioneer._epsilon = 0.0

    bids = [
        {"node_id": "high-rep", "reputation": 0.9, "bid_price": 100.0, "capability_match": 1.0},
        {"node_id": "cheap", "reputation": 0.1, "bid_price": 1.0, "capability_match": 1.0},
    ]

    # Result should be high-rep
    winner1 = auctioneer.select_winner(bids)
    assert winner1["node_id"] == "high-rep"

    # 2. Change to Price Dominant (Rep weight 0.1, Price 0.9)
    params2 = {
        "epsilon": 0.0,
        "weight_reputation": 0.1,
        "weight_price": 0.9,
        "weight_capability": 0.0,
        "reputation_floor": 0.0
    }
    config_file.write_text(json.dumps(params2))

    # Manually trigger reload (In real system, a file watcher would do this or it would be re-read)
    config.load()

    # Result should now be cheap
    winner2 = auctioneer.select_winner(bids)
    assert winner2["node_id"] == "cheap"
