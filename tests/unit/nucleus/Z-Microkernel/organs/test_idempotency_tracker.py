# ---
# domain: Z-Microkernel
# layer: test
# status: active
# ---
from __future__ import annotations

import time

import pytest

from nucleus.Z_Microkernel.organs.idempotency_tracker import (
    IdempotencyRecord,
    IdempotencyTracker,
)


@pytest.fixture()
def tracker():
    t = IdempotencyTracker.__new__(IdempotencyTracker)
    t._records = {}
    t._duplicates_prevented = 0
    return t


# ------------------------------------------------------------------
# check_and_set
# ------------------------------------------------------------------

class TestCheckAndSet:
    def test_first_call_not_duplicate(self, tracker):
        is_dup, result = tracker.check_and_set("key-1")
        assert is_dup is False
        assert result is None

    def test_second_call_is_duplicate(self, tracker):
        tracker.check_and_set("key-1")
        is_dup, _ = tracker.check_and_set("key-1")
        assert is_dup is True

    def test_cached_result_returned(self, tracker):
        tracker.check_and_set("key-1")
        tracker.set_result("key-1", {"status": "ok"})
        is_dup, result = tracker.check_and_set("key-1")
        assert is_dup is True
        assert result == {"status": "ok"}


# ------------------------------------------------------------------
# is_duplicate / get_cached_result
# ------------------------------------------------------------------

class TestDuplicateQuery:
    def test_is_duplicate_false(self, tracker):
        assert tracker.is_duplicate("nope") is False

    def test_is_duplicate_true(self, tracker):
        tracker.check_and_set("key-1")
        assert tracker.is_duplicate("key-1") is True

    def test_get_cached_result_none(self, tracker):
        assert tracker.get_cached_result("nope") is None

    def test_get_cached_result_after_set(self, tracker):
        tracker.check_and_set("key-1")
        tracker.set_result("key-1", {"v": 42})
        assert tracker.get_cached_result("key-1") == {"v": 42}


# ------------------------------------------------------------------
# Expiry / GC
# ------------------------------------------------------------------

class TestExpiryGC:
    def test_expired_key_not_duplicate(self, tracker):
        record = IdempotencyRecord(
            key="old", created_at=time.time() - 999999, ttl_seconds=1
        )
        tracker._records["old"] = record
        assert tracker.is_duplicate("old") is False

    def test_gc_expired(self, tracker):
        record = IdempotencyRecord(
            key="old", created_at=time.time() - 999999, ttl_seconds=1
        )
        tracker._records["old"] = record
        tracker.check_and_set("fresh")
        removed = tracker.gc_expired()
        assert removed == 1
        assert "old" not in tracker._records


# ------------------------------------------------------------------
# Stats
# ------------------------------------------------------------------

class TestStats:
    def test_stats_initial(self, tracker):
        stats = tracker.get_stats()
        assert stats["total_keys"] == 0
        assert stats["duplicates_prevented"] == 0

    def test_stats_after_duplicates(self, tracker):
        tracker.check_and_set("k1")
        tracker.check_and_set("k1")
        tracker.check_and_set("k1")
        stats = tracker.get_stats()
        assert stats["total_keys"] == 1
        assert stats["duplicates_prevented"] == 2
