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
# Test Forgetting Curve Engine ≡ Test
# 内涵 ≝ {Test, Forgetting, Curve, Engine}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestForgettingCurveEngine)}
# 功能 ⊢ {Test_Forgetting, Forgetting_Curve, Curve_Init}
# =============================================================================

# ---
# domain: D-Memory
# layer: test
# status: active
# ---

import time

import pytest

from organs.D_Memory.organs.forgetting_curve_engine import (
    ForgettingCurveEngine,
    MemoryItem,
)


@pytest.fixture()
def engine() -> ForgettingCurveEngine:
    return ForgettingCurveEngine()


class TestMemoryItemDefaults:
    def test_defaults(self) -> None:
        m = MemoryItem(item_id="x", content="hi", last_reviewed=1.0)
        assert m.strength == 1.0
        assert m.review_count == 0
        assert m.importance == 0.5


class TestStore:
    def test_store_creates_item(self, engine: ForgettingCurveEngine) -> None:
        engine.store("m1", "hello world")
        item = engine.get_item("m1")
        assert item is not None
        assert item.content == "hello world"
        assert item.review_count == 1

    def test_store_with_importance(self, engine: ForgettingCurveEngine) -> None:
        engine.store("m1", "important", importance=0.9)
        assert engine.get_item("m1").importance == 0.9

    def test_get_missing(self, engine: ForgettingCurveEngine) -> None:
        assert engine.get_item("nope") is None


class TestReview:
    def test_review_increases_count(self, engine: ForgettingCurveEngine) -> None:
        engine.store("m1", "data")
        engine.review("m1")
        assert engine.get_item("m1").review_count == 2

    def test_review_increases_strength(self, engine: ForgettingCurveEngine) -> None:
        engine.store("m1", "data", importance=1.0)
        original = engine.get_item("m1").strength
        engine.review("m1")
        assert engine.get_item("m1").strength > original

    def test_review_missing_item(self, engine: ForgettingCurveEngine) -> None:
        engine.review("nope")  # should not raise


class TestRetention:
    def test_fresh_item_high_retention(self, engine: ForgettingCurveEngine) -> None:
        engine.store("m1", "data")
        retention = engine.get_retention("m1")
        assert retention > 0.9

    def test_old_item_low_retention(self, engine: ForgettingCurveEngine) -> None:
        engine.store("m1", "data")
        far_future = time.time() + 100_000
        retention = engine.get_retention("m1", current_time=far_future)
        assert retention < 0.1

    def test_missing_item_zero(self, engine: ForgettingCurveEngine) -> None:
        assert engine.get_retention("nope") == 0.0


class TestDueForReview:
    def test_fresh_items_not_due(self, engine: ForgettingCurveEngine) -> None:
        engine.store("m1", "data")
        assert engine.get_due_for_review(threshold=0.5) == []

    def test_old_items_due(self, engine: ForgettingCurveEngine) -> None:
        engine.store("m1", "data")
        far = time.time() + 100_000
        due = engine.get_due_for_review(threshold=0.5, current_time=far)
        assert "m1" in due


class TestDecayAll:
    def test_decay_reduces_strength(self, engine: ForgettingCurveEngine) -> None:
        engine.store("m1", "data")
        original = engine.get_item("m1").strength
        far = time.time() + 50
        engine.decay_all(current_time=far)
        assert engine.get_item("m1").strength <= original


class TestPruneForgotten:
    def test_prune_removes_forgotten(self, engine: ForgettingCurveEngine) -> None:
        engine.store("m1", "data")
        far = time.time() + 1_000_000
        pruned = engine.prune_forgotten(threshold=0.5, current_time=far)
        assert "m1" in pruned
        assert engine.get_item("m1") is None

    def test_prune_keeps_recent(self, engine: ForgettingCurveEngine) -> None:
        engine.store("m1", "data")
        pruned = engine.prune_forgotten(threshold=0.5)
        assert pruned == []


class TestStats:
    def test_empty_stats(self, engine: ForgettingCurveEngine) -> None:
        stats = engine.get_stats()
        assert stats["total_items"] == 0

    def test_stats_with_items(self, engine: ForgettingCurveEngine) -> None:
        engine.store("m1", "data")
        engine.store("m2", "more")
        stats = engine.get_stats()
        assert stats["total_items"] == 2
        assert stats["avg_retention"] > 0
