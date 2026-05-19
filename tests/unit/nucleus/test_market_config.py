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
# Test Market Config ≡ Test
# 内涵 ≝ {Test, Market, Config}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestMarketConfig)}
# 功能 ⊢ {Test_Market, Market_Config, Config_Init}
# =============================================================================

import json
from unittest.mock import patch

from nucleus.Z_Core.L0_Genome.market_config import MarketConfig


def test_load_market_params(tmp_path):
    """Verify that market parameters are loaded from JSON."""
    config_dir = tmp_path / "config" / "core"
    config_dir.mkdir(parents=True)
    config_file = config_dir / "market_params.json"

    params = {
        "epsilon": 0.1,
        "weight_reputation": 0.4,
        "weight_price": 0.4,
        "weight_capability": 0.2,
        "reputation_floor": 0.4
    }
    config_file.write_text(json.dumps(params))

    # Mock PathResolver or environment to use tmp_path
    with patch("nucleus.Z_Core.L0_Genome.path_resolver.PathResolver.get_config_dir", return_value=config_dir.parent):
        config = MarketConfig()
        assert config.epsilon == 0.1
        assert config.weight_reputation == 0.4
        assert config.weight_price == 0.4
        assert config.reputation_floor == 0.4

def test_default_market_params():
    """Verify default values if file is missing."""
    config = MarketConfig(config_path="/non/existent/path.json")
    assert config.epsilon == 0.05
    assert config.weight_reputation == 0.5
