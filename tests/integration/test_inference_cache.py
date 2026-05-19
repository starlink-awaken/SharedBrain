from __future__ import annotations

# =============================================================================
# tests/integration/test_inference_cache.py
# TRK-015 Federated Inference - Edge Caching Integration Tests
# =============================================================================

"""
---
Type: Test
Layer: L4
Domain: D-Memory
Status: ACTIVE
Updated: 2026-03-18
Authority: organs/D-Memory/AGENTS.md
Keywords: [trk-015, edge-cache, inference, integration]
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Inference Cache ≡ Test
# 内涵 ≝ {Test, Inference, Cache}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestInferenceCache)}
# 功能 ⊢ {Test_Inference, Inference_Cache, Cache_Init}
# =============================================================================



import os
import tempfile
import time

import pytest

from organs.D_Memory.organs.fact_graph import FactGraph

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def cached_graph():
    """Create a FactGraph instance with edge caching for testing."""
    fd, db_path = tempfile.mkstemp(suffix=".db")
    os.close(fd)

    graph = FactGraph(db_path=db_path)

    yield graph

    try:
        os.unlink(db_path)
    except FileNotFoundError:
        pass


# ---------------------------------------------------------------------------
# Cache Hit Rate Tests
# ---------------------------------------------------------------------------


class TestCacheHitRate:
    """Test cache hit rate increases with repeated queries."""

    def test_cache_hit_rate_increases(self, cached_graph):
        """
        [TRK-015] Test that repeated queries show increasing cache hit rate.

        This test:
        1. Adds a test fact
        2. Queries it multiple times
        3. Verifies cache hit rate increases
        """
        # Setup: Add test fact
        cached_graph.add_fact("TEST-SUBJECT", "TEST-PREDICATE", "TEST-OBJECT")

        # Clear any existing cache stats
        initial_stats = cached_graph.get_cache_stats()
        initial_stats.get("hits", 0)
        initial_misses = initial_stats.get("misses", 0)

        # First query - should be a cache miss (populate cache)
        result1 = cached_graph.query("TEST-SUBJECT", "TEST-PREDICATE", "TEST-OBJECT")
        assert len(result1) == 1
        assert result1[0]["sub"] == "TEST-SUBJECT"

        stats_after_first = cached_graph.get_cache_stats()
        hits_after_first = stats_after_first.get("hits", 0)
        misses_after_first = stats_after_first.get("misses", 0)

        # First query should increment misses (cache was empty)
        assert misses_after_first > initial_misses, "First query should be a cache miss"

        # Second query - should be a cache hit
        result2 = cached_graph.query("TEST-SUBJECT", "TEST-PREDICATE", "TEST-OBJECT")
        assert len(result2) == 1
        assert result2[0]["sub"] == "TEST-SUBJECT"

        stats_after_second = cached_graph.get_cache_stats()
        hits_after_second = stats_after_second.get("hits", 0)

        # Second query should increment hits
        assert hits_after_second > hits_after_first, "Second query should be a cache hit"

        # Verify hit rate calculation
        total_requests = hits_after_second + misses_after_first
        if total_requests > 0:
            hit_rate = hits_after_second / total_requests
            assert hit_rate >= 0.5, f"Hit rate should be at least 50% (actual: {hit_rate:.2%})"


# ---------------------------------------------------------------------------
# Cache Invalidation Tests
# ---------------------------------------------------------------------------


class TestCacheInvalidation:
    """Test cache invalidation on write operations."""

    def test_cache_invalidation_on_write(self, cached_graph):
        """
        [TRK-015] Test that add_fact invalidates relevant cache entries.

        This test:
        1. Queries for a fact (cache miss, populates cache)
        2. Queries again (cache hit)
        3. Adds a new fact with same subject/predicate
        4. Queries again - should see updated data (cache invalidated)
        """
        # Setup: Add initial fact
        cached_graph.add_fact("INVALIDATE-SUB", "INVALIDATE-PRED", "OBJECT-1")

        # First query - cache miss and populate
        result1 = cached_graph.query("INVALIDATE-SUB", "INVALIDATE-PRED", None)
        assert len(result1) == 1
        assert result1[0]["obj"] == "OBJECT-1"

        stats_before_add = cached_graph.get_cache_stats()
        hits_before_add = stats_before_add.get("hits", 0)

        # Second query - should be cache hit
        result2 = cached_graph.query("INVALIDATE-SUB", "INVALIDATE-PRED", None)
        assert len(result2) == 1

        stats_after_hit = cached_graph.get_cache_stats()
        hits_after_hit = stats_after_hit.get("hits", 0)
        assert hits_after_hit > hits_before_add, "Second query should be a cache hit"

        # Add new fact with same subject/predicate - should invalidate cache
        cached_graph.add_fact("INVALIDATE-SUB", "INVALIDATE-PRED", "OBJECT-2")

        # Query again - should see both facts and cache should have been invalidated
        result3 = cached_graph.query("INVALIDATE-SUB", "INVALIDATE-PRED", None)
        assert len(result3) == 2, "Should see both objects after invalidation"

        # Verify cache was cleared by checking it had to re-query
        cached_graph.get_cache_stats()
        # The cache pattern "INVALIDATE-SUB:INVALIDATE-PRED:*" was invalidated


# ---------------------------------------------------------------------------
# Vector Clock Cache Invalidation Tests
# ---------------------------------------------------------------------------


class TestVectorClockInvalidation:
    """Test cache flush on vector clock updates."""

    def test_cache_invalidation_on_vector_clock(self, cached_graph):
        """
        [TRK-015] Test that vector clock updates flush all fact cache.

        This test:
        1. Queries a fact (populates cache)
        2. Performs merge_remote_snapshot (vector clock update)
        3. Verifies "fact:*" pattern was invalidated
        """
        # Setup: Add test fact
        cached_graph.add_fact("VC-SUB", "VC-PRED", "VC-OBJ")

        # Populate cache
        result1 = cached_graph.query("VC-SUB", "VC-PRED", "VC-OBJ")
        assert len(result1) == 1

        stats_before_merge = cached_graph.get_cache_stats()
        cache_size_before = stats_before_merge.get("size", 0)
        assert cache_size_before > 0, "Cache should have entries after first query"

        # Create remote snapshot with vector clock
        remote_snapshot = {
            "snapshot_metadata": {
                "snapshot_id": "test-snapshot-1",
                "generated_at": time.time(),
                "node_id": "remote-node",
                "fact_count": 1,
            },
            "facts": [
                {
                    "sub": "VC-SUB",
                    "pred": "VC-PRED",
                    "obj": "VC-OBJ",
                    "metadata": {},
                    "timestamp": time.time(),
                    "importance": 1.0,
                    "vector_clock": '{"remote-node": 1}',
                    "lamport_clock": 1,
                    "source_node_id": "remote-node",
                }
            ],
        }

        # Merge remote snapshot (should invalidate "fact:*")
        merge_result = cached_graph.merge_remote_snapshot(remote_snapshot)
        assert merge_result["applied_count"] >= 0

        # Check cache was flushed
        stats_after_merge = cached_graph.get_cache_stats()
        cache_size_after = stats_after_merge.get("size", 0)

        # Cache should be empty or smaller after "fact:*" invalidation
        assert cache_size_after < cache_size_before, (
            "Cache should be flushed after vector clock merge"
        )


# ---------------------------------------------------------------------------
# Cache Stats Tests
# ---------------------------------------------------------------------------


class TestCacheStats:
    """Test cache statistics and metrics."""

    def test_cache_stats_returns_valid_structure(self, cached_graph):
        """[TRK-015] Test that get_cache_stats returns valid metrics."""
        stats = cached_graph.get_cache_stats()

        # Verify required fields exist
        assert "hit_rate" in stats
        assert "hits" in stats
        assert "misses" in stats
        assert "size" in stats
        assert "max_size" in stats

        # Verify data types
        assert isinstance(stats["hit_rate"], (int, float))
        assert isinstance(stats["hits"], int)
        assert isinstance(stats["misses"], int)
        assert isinstance(stats["size"], int)
        assert isinstance(stats["max_size"], int)

        # Verify values are within expected ranges
        assert 0.0 <= stats["hit_rate"] <= 1.0
        assert stats["hits"] >= 0
        assert stats["misses"] >= 0
        assert stats["size"] >= 0
        assert stats["max_size"] == 500  # Our configured max size
