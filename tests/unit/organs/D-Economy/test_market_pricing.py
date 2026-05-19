from __future__ import annotations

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
# Test Market Pricing ≡ Test
# 内涵 ≝ {Test, Market, Pricing}
# 外延 ≝ {e | e ∈ D-Economy ∧ implements(e, TestMarketPricing)}
# 功能 ⊢ {Test_Market, Market_Pricing, Pricing_Init}
# =============================================================================

# ---
# domain: D-Economy
# layer: tests
# status: active
# ---

"""Tests for the market sub-package: NectarMarket (pricing) + UtilityScorer."""

import pytest

from organs.D_Economy.organs.market.nectar_market import NectarMarket
from organs.D_Economy.organs.market.utility_scorer import UtilityScorer

# ── NectarMarket ──────────────────────────────────────────────────────────────


class TestNectarMarketInit:
    def test_default_config_base_price(self) -> None:
        market = NectarMarket()
        assert market.config.base_price == 1.0

    def test_default_config_min_max(self) -> None:
        market = NectarMarket()
        assert market.config.min_price == 0.1
        assert market.config.max_price == 10.0

    def test_custom_config(self) -> None:
        market = NectarMarket(base_price=2.0, min_price=0.5, max_price=5.0)
        assert market.config.base_price == 2.0
        assert market.config.min_price == 0.5
        assert market.config.max_price == 5.0

    def test_initial_transaction_count_zero(self) -> None:
        market = NectarMarket()
        assert market.get_market_stats()["transaction_count"] == 0


class TestAdjustWeights:
    def test_weights_sum_to_one(self) -> None:
        market = NectarMarket()
        weights = market.adjust_weights(demand_signal=3.0, supply_signal=7.0)
        assert abs(sum(weights.values()) - 1.0) < 0.001

    def test_equal_signals_balanced(self) -> None:
        market = NectarMarket()
        weights = market.adjust_weights(demand_signal=1.0, supply_signal=1.0)
        assert abs(weights["demand_weight"] - 0.5) < 1e-9

    def test_zero_demand_signal_no_crash(self) -> None:
        """Edge case: demand_signal=0 must not crash."""
        market = NectarMarket()
        weights = market.adjust_weights(demand_signal=0.0, supply_signal=5.0)
        assert abs(sum(weights.values()) - 1.0) < 0.001

    def test_both_zero_returns_balanced(self) -> None:
        market = NectarMarket()
        weights = market.adjust_weights(demand_signal=0.0, supply_signal=0.0)
        assert abs(weights["demand_weight"] - 0.5) < 1e-9
        assert abs(weights["supply_weight"] - 0.5) < 1e-9

    def test_high_demand_dominates(self) -> None:
        market = NectarMarket()
        weights = market.adjust_weights(demand_signal=9.0, supply_signal=1.0)
        assert weights["demand_weight"] > weights["supply_weight"]


class TestGetCurrentPrice:
    def test_price_in_valid_range(self) -> None:
        market = NectarMarket()
        price = market.get_current_price("agent-1", "inference")
        assert market.config.min_price <= price <= market.config.max_price

    def test_price_respects_min_clamp(self) -> None:
        market = NectarMarket(base_price=0.001, min_price=0.5)
        market.set_signals(demand_signal=0.0, supply_signal=1000.0)
        price = market.get_current_price("agent-x", "cheap")
        assert price >= market.config.min_price

    def test_price_respects_max_clamp(self) -> None:
        market = NectarMarket(base_price=9999.0, max_price=5.0)
        price = market.get_current_price("agent-y", "expensive")
        assert price <= market.config.max_price


class TestRecordTransaction:
    def test_increments_transaction_count(self) -> None:
        market = NectarMarket()
        market.record_transaction("agent-1", "inference", 1.0)
        market.record_transaction("agent-2", "training", 2.5)
        assert market.get_market_stats()["transaction_count"] == 2

    def test_accumulates_total_volume(self) -> None:
        market = NectarMarket()
        market.record_transaction("agent-1", "inference", 3.0)
        market.record_transaction("agent-1", "inference", 7.0)
        assert abs(market.get_market_stats()["total_volume"] - 10.0) < 1e-9

    def test_negative_amount_raises(self) -> None:
        market = NectarMarket()
        with pytest.raises(ValueError):
            market.record_transaction("agent-1", "inference", -1.0)


class TestGetMarketStats:
    def test_stats_keys_present(self) -> None:
        market = NectarMarket()
        stats = market.get_market_stats()
        assert {"avg_price", "total_volume", "transaction_count"} <= stats.keys()

    def test_avg_price_before_transactions_is_base_price(self) -> None:
        market = NectarMarket(base_price=3.0)
        assert market.get_market_stats()["avg_price"] == 3.0


# ── UtilityScorer ─────────────────────────────────────────────────────────────


class TestUtilityScorerScoreTask:
    def test_score_in_unit_range(self) -> None:
        scorer = UtilityScorer()
        score = scorer.score_task({"priority": 5, "complexity": 0.5, "urgency": 0.5})
        assert 0.0 <= score <= 1.0

    def test_max_priority_high_score(self) -> None:
        scorer = UtilityScorer()
        score = scorer.score_task(
            {"priority": 10, "complexity": 1.0, "urgency": 1.0, "domain": "D-Code"}
        )
        assert score > 0.8

    def test_all_zeros_low_score(self) -> None:
        scorer = UtilityScorer()
        score = scorer.score_task({"priority": 0, "complexity": 0.0, "urgency": 0.0})
        assert score == 0.0

    def test_domain_key_ignored(self) -> None:
        scorer = UtilityScorer()
        score = scorer.score_task(
            {"priority": 5, "complexity": 0.5, "urgency": 0.5, "domain": "D-Ops"}
        )
        assert 0.0 <= score <= 1.0


class TestUtilityScorerScoreBatch:
    def test_batch_returns_correct_length(self) -> None:
        scorer = UtilityScorer()
        tasks = [
            {"priority": 3, "complexity": 0.2, "urgency": 0.1},
            {"priority": 7, "complexity": 0.8, "urgency": 0.9},
            {"priority": 5, "complexity": 0.5, "urgency": 0.5},
        ]
        scores = scorer.score_batch(tasks)
        assert len(scores) == 3

    def test_empty_batch_returns_empty(self) -> None:
        scorer = UtilityScorer()
        assert scorer.score_batch([]) == []


class TestUtilityScorerCalibrate:
    def test_calibrate_adjusts_weights(self) -> None:
        scorer = UtilityScorer()
        original = scorer.weights["priority"]
        scorer.calibrate([0.1, 0.05, 0.2, 0.15])  # low → inflate priority
        assert scorer.weights["priority"] > original

    def test_calibrate_weights_sum_to_one(self) -> None:
        scorer = UtilityScorer()
        scorer.calibrate([0.9, 0.85, 0.95])  # high → deflate
        assert abs(sum(scorer.weights.values()) - 1.0) < 1e-9

    def test_calibrate_empty_list_no_op(self) -> None:
        scorer = UtilityScorer()
        before = dict(scorer.weights)
        scorer.calibrate([])
        assert scorer.weights == before
