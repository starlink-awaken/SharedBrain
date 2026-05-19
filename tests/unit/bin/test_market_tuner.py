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
# Test Market Tuner ≡ Test
# 内涵 ≝ {Test, Market, Tuner}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestMarketTuner)}
# 功能 ⊢ {Test_Market, Market_Tuner, Tuner_Init}
# =============================================================================

from unittest.mock import AsyncMock, patch

import pytest

from bin.ops.tune_market import MarketTuner


def test_gini_coefficient_calculation():
    """Verify Gini coefficient (inequality metric) logic."""
    tuner = MarketTuner()

    # 1. Perfect equality: [10, 10, 10, 10] -> Gini = 0
    assert tuner.calculate_gini([10, 10, 10, 10]) == 0.0

    # 2. Maximum inequality: [40, 0, 0, 0] -> Gini = 1.0 (or close to it)
    # Gini formula: (2 * sum(i*yi) / (n * sum(yi))) - (n + 1) / n
    gini_high = tuner.calculate_gini([40, 0, 0, 0])
    assert gini_high > 0.7

@pytest.mark.asyncio
async def test_market_tuner_sweep():
    """Verify that tuner can run a parameter sweep."""
    tuner = MarketTuner()

    # Mock the stress test function
    with patch("bin.ops.tune_market.run_optimization_test", new_callable=AsyncMock) as mock_test:
        mock_test.return_value = {"node-1": 10, "node-2": 5}
        results = await tuner.run_sweep(iterations=2)
        assert len(results) == 2
        assert mock_test.call_count == 2
