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
# Test Memory Tiering Policy ≡ Test
# 内涵 ≝ {Test, Memory, Tiering, Policy}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestMemoryTieringPolicy)}
# 功能 ⊢ {Test_Memory, Memory_Tiering, Tiering_Init}
# =============================================================================

# ---
# domain: D-Memory
# layer: test
# status: active
# description: Tests for MemoryTieringPolicy
# ---

import threading
from datetime import UTC, datetime, timedelta

import pytest

from organs.D_Memory.organs.memory_tiering_policy import (
    MemoryEntry,
    MemoryTier,
    MemoryTieringPolicy,
    TieringRule,
)


@pytest.fixture()
def policy() -> MemoryTieringPolicy:
    return MemoryTieringPolicy()


def _make_entry(
    entry_id: str = "e1",
    tier: MemoryTier = MemoryTier.HOT,
    access_count: int = 10,
    size_bytes: int = 1024,
    age_days: int = 0,
) -> MemoryEntry:
    created = datetime.now(UTC) - timedelta(days=age_days)
    return MemoryEntry(
        entry_id=entry_id,
        tier=tier,
        data=f"data-{entry_id}",
        access_count=access_count,
        created_at=created,
        last_accessed=datetime.now(UTC),
        size_bytes=size_bytes,
    )


# ---- MemoryTier enum ----


class TestMemoryTierEnum:
    def test_all_tiers(self) -> None:
        assert set(MemoryTier) == {
            MemoryTier.HOT,
            MemoryTier.WARM,
            MemoryTier.COLD,
            MemoryTier.ARCHIVE,
        }


# ---- add_rule / remove_rule ----


class TestRules:
    def test_add_valid_rule(self, policy: MemoryTieringPolicy) -> None:
        rule = TieringRule(MemoryTier.HOT, MemoryTier.WARM, "access_count_below", 5)
        policy.add_rule(rule)

    def test_add_invalid_condition_raises(self, policy: MemoryTieringPolicy) -> None:
        rule = TieringRule(MemoryTier.HOT, MemoryTier.WARM, "invalid_cond", 5)
        with pytest.raises(ValueError, match="Invalid condition"):
            policy.add_rule(rule)

    def test_remove_rule(self, policy: MemoryTieringPolicy) -> None:
        rule = TieringRule(MemoryTier.HOT, MemoryTier.WARM, "access_count_below", 5)
        policy.add_rule(rule)
        policy.remove_rule(0)

    def test_remove_rule_out_of_range(self, policy: MemoryTieringPolicy) -> None:
        with pytest.raises(IndexError, match="out of range"):
            policy.remove_rule(0)


# ---- add_entry ----


class TestAddEntry:
    def test_add_entry(self, policy: MemoryTieringPolicy) -> None:
        entry = _make_entry()
        policy.add_entry(entry)
        stats = policy.get_tier_stats()
        assert stats["hot"]["count"] == 1


# ---- evaluate ----


class TestEvaluate:
    def test_evaluate_triggers_access_count_below(self, policy: MemoryTieringPolicy) -> None:
        rule = TieringRule(MemoryTier.HOT, MemoryTier.WARM, "access_count_below", 5)
        policy.add_rule(rule)
        entry = _make_entry(access_count=2)
        policy.add_entry(entry)
        new_tier = policy.evaluate("e1")
        assert new_tier == MemoryTier.WARM

    def test_evaluate_no_match(self, policy: MemoryTieringPolicy) -> None:
        rule = TieringRule(MemoryTier.HOT, MemoryTier.WARM, "access_count_below", 5)
        policy.add_rule(rule)
        entry = _make_entry(access_count=100)
        policy.add_entry(entry)
        assert policy.evaluate("e1") is None

    def test_evaluate_age_days_above(self, policy: MemoryTieringPolicy) -> None:
        rule = TieringRule(MemoryTier.HOT, MemoryTier.COLD, "age_days_above", 30)
        policy.add_rule(rule)
        entry = _make_entry(age_days=60)
        policy.add_entry(entry)
        assert policy.evaluate("e1") == MemoryTier.COLD

    def test_evaluate_size_above(self, policy: MemoryTieringPolicy) -> None:
        rule = TieringRule(MemoryTier.HOT, MemoryTier.WARM, "size_above", 500)
        policy.add_rule(rule)
        entry = _make_entry(size_bytes=1000)
        policy.add_entry(entry)
        assert policy.evaluate("e1") == MemoryTier.WARM

    def test_evaluate_nonexistent_raises(self, policy: MemoryTieringPolicy) -> None:
        with pytest.raises(KeyError, match="not found"):
            policy.evaluate("nope")


# ---- evaluate_all ----


class TestEvaluateAll:
    def test_evaluate_all(self, policy: MemoryTieringPolicy) -> None:
        rule = TieringRule(MemoryTier.HOT, MemoryTier.WARM, "access_count_below", 5)
        policy.add_rule(rule)
        policy.add_entry(_make_entry("e1", access_count=1))
        policy.add_entry(_make_entry("e2", access_count=100))
        results = policy.evaluate_all()
        assert "e1" in results
        assert "e2" not in results

    def test_evaluate_all_empty(self, policy: MemoryTieringPolicy) -> None:
        assert policy.evaluate_all() == {}


# ---- promote / demote ----


class TestPromoteDemote:
    def test_promote(self, policy: MemoryTieringPolicy) -> None:
        entry = _make_entry(tier=MemoryTier.WARM)
        policy.add_entry(entry)
        policy.promote("e1")
        stats = policy.get_tier_stats()
        assert stats["hot"]["count"] == 1
        assert stats["warm"]["count"] == 0

    def test_promote_already_hot_raises(self, policy: MemoryTieringPolicy) -> None:
        policy.add_entry(_make_entry(tier=MemoryTier.HOT))
        with pytest.raises(ValueError, match="hottest"):
            policy.promote("e1")

    def test_demote(self, policy: MemoryTieringPolicy) -> None:
        policy.add_entry(_make_entry(tier=MemoryTier.HOT))
        policy.demote("e1")
        stats = policy.get_tier_stats()
        assert stats["warm"]["count"] == 1

    def test_demote_already_archive_raises(self, policy: MemoryTieringPolicy) -> None:
        policy.add_entry(_make_entry(tier=MemoryTier.ARCHIVE))
        with pytest.raises(ValueError, match="coldest"):
            policy.demote("e1")

    def test_promote_nonexistent_raises(self, policy: MemoryTieringPolicy) -> None:
        with pytest.raises(KeyError, match="not found"):
            policy.promote("nope")

    def test_demote_nonexistent_raises(self, policy: MemoryTieringPolicy) -> None:
        with pytest.raises(KeyError, match="not found"):
            policy.demote("nope")


# ---- compress ----


class TestCompress:
    def test_compress_halves_size(self, policy: MemoryTieringPolicy) -> None:
        policy.add_entry(_make_entry(size_bytes=1000))
        policy.compress("e1")
        stats = policy.get_tier_stats()
        assert stats["hot"]["total_size"] == 500

    def test_compress_already_compressed_raises(self, policy: MemoryTieringPolicy) -> None:
        policy.add_entry(_make_entry(size_bytes=1000))
        policy.compress("e1")
        with pytest.raises(ValueError, match="already compressed"):
            policy.compress("e1")

    def test_compress_nonexistent_raises(self, policy: MemoryTieringPolicy) -> None:
        with pytest.raises(KeyError, match="not found"):
            policy.compress("nope")


# ---- archive ----


class TestArchive:
    def test_archive_moves_to_archive(self, policy: MemoryTieringPolicy) -> None:
        policy.add_entry(_make_entry(tier=MemoryTier.HOT))
        policy.archive("e1")
        stats = policy.get_tier_stats()
        assert stats["archive"]["count"] == 1

    def test_archive_nonexistent_raises(self, policy: MemoryTieringPolicy) -> None:
        with pytest.raises(KeyError, match="not found"):
            policy.archive("nope")


# ---- cleanup_expired ----


class TestCleanupExpired:
    def test_cleanup_removes_old(self, policy: MemoryTieringPolicy) -> None:
        policy.add_entry(_make_entry("old1", age_days=100))
        policy.add_entry(_make_entry("new1", age_days=1))
        removed = policy.cleanup_expired(ttl_days=30)
        assert "old1" in removed
        assert "new1" not in removed

    def test_cleanup_none_expired(self, policy: MemoryTieringPolicy) -> None:
        policy.add_entry(_make_entry("new1", age_days=1))
        assert policy.cleanup_expired(ttl_days=30) == []


# ---- get_tier_stats ----


class TestGetTierStats:
    def test_stats_empty(self, policy: MemoryTieringPolicy) -> None:
        stats = policy.get_tier_stats()
        for tier in MemoryTier:
            assert stats[tier.value]["count"] == 0
            assert stats[tier.value]["total_size"] == 0

    def test_stats_populated(self, policy: MemoryTieringPolicy) -> None:
        policy.add_entry(_make_entry("e1", tier=MemoryTier.HOT, size_bytes=100))
        policy.add_entry(_make_entry("e2", tier=MemoryTier.HOT, size_bytes=200))
        policy.add_entry(_make_entry("e3", tier=MemoryTier.COLD, size_bytes=50))
        stats = policy.get_tier_stats()
        assert stats["hot"]["count"] == 2
        assert stats["hot"]["total_size"] == 300
        assert stats["cold"]["count"] == 1


# ---- thread safety ----


class TestThreadSafety:
    def test_concurrent_add_and_evaluate(self) -> None:
        tp = MemoryTieringPolicy()
        rule = TieringRule(MemoryTier.HOT, MemoryTier.WARM, "access_count_below", 5)
        tp.add_rule(rule)
        errors: list[Exception] = []

        def add_and_eval(i: int) -> None:
            try:
                entry = _make_entry(f"e{i}", access_count=1)
                tp.add_entry(entry)
                tp.evaluate(f"e{i}")
            except (KeyError, ValueError) as exc:
                errors.append(exc)

        threads = [threading.Thread(target=add_and_eval, args=(i,)) for i in range(50)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        assert not errors
