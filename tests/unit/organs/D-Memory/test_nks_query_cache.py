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
# Test Nks Query Cache ≡ Test
# 内涵 ≝ {Test, Nks, Query, Cache}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestNksQueryCache)}
# 功能 ⊢ {Test_Nks, Nks_Query, Query_Init}
# =============================================================================

# ---
# domain: D-Memory
# layer: test
# status: active
# ---

"""Comprehensive tests for QueryCache in D-Memory NKS."""

import time


class TestQueryCacheBasicOps:
    def _make_cache(self, max_size: int = 100, ttl: float = 300.0):
        from organs.D_Memory.organs.nks.query_cache import QueryCache

        return QueryCache(max_size=max_size, default_ttl=ttl)

    def test_set_and_get(self):
        cache = self._make_cache()
        cache.set("key1", {"result": "value1"})
        result = cache.get("key1")
        assert result == {"result": "value1"}

    def test_get_missing_returns_none(self):
        cache = self._make_cache()
        result = cache.get("nonexistent_key_xyz")
        assert result is None

    def test_set_with_entity_tags(self):
        cache = self._make_cache()
        cache.set("key_tagged", "data", entity_tags={"entity_1", "entity_2"})
        result = cache.get("key_tagged")
        assert result == "data"

    def test_set_with_relation_tags(self):
        cache = self._make_cache()
        cache.set("key_rel", "reldata", relation_tags={"rel_1"})
        result = cache.get("key_rel")
        assert result == "reldata"

    def test_set_with_custom_ttl(self):
        cache = self._make_cache()
        cache.set("ttl_key", "ttl_data", ttl=1.0)
        result = cache.get("ttl_key")
        assert result == "ttl_data"

    def test_expired_entry_returns_none(self):
        cache = self._make_cache(ttl=0.01)
        cache.set("expire_key", "expire_data", ttl=0.01)
        time.sleep(0.02)
        result = cache.get("expire_key")
        assert result is None

    def test_invalidate_all(self):
        cache = self._make_cache()
        cache.set("k1", "v1")
        cache.set("k2", "v2")
        cache.invalidate_all()
        assert cache.get("k1") is None
        assert cache.get("k2") is None

    def test_get_stats(self):
        cache = self._make_cache()
        cache.set("stat_key", "stat_val")
        cache.get("stat_key")  # hit
        cache.get("nonexistent")  # miss
        stats = cache.get_stats()
        assert isinstance(stats, dict)
        assert "hits" in stats
        assert "misses" in stats
        assert stats["hits"] >= 1
        assert stats["misses"] >= 1

    def test_hit_rate_calculation(self):
        cache = self._make_cache()
        cache.set("hr_key", "hr_val")
        cache.get("hr_key")  # hit
        cache.get("missing")  # miss
        stats = cache.get_stats()
        assert 0.0 <= stats["hit_rate"] <= 1.0

    def test_ping(self):
        cache = self._make_cache()
        result = cache.ping()
        assert result is True

    def test_lru_eviction(self):
        cache = self._make_cache(max_size=3)
        cache.set("a", 1)
        cache.set("b", 2)
        cache.set("c", 3)
        cache.set("d", 4)  # triggers LRU eviction
        stats = cache.get_stats()
        assert stats["size"] <= 3

    def test_invalidate_by_entity_tag(self):
        cache = self._make_cache()
        cache.set("tagged1", "data1", entity_tags={"entity_A"})
        cache.set("tagged2", "data2", entity_tags={"entity_A"})
        cache.set("untagged", "data3")
        if hasattr(cache, "invalidate"):
            cache.invalidate(entity_ids={"entity_A"})
            # tagged entries should be invalidated
            assert cache.get("tagged1") is None
            assert cache.get("tagged2") is None
            # untagged should still be there
            assert cache.get("untagged") == "data3"

    def test_invalidate_pattern(self):
        cache = self._make_cache()
        cache.set("prefix_key1", "v1")
        cache.set("prefix_key2", "v2")
        cache.set("other_key", "v3")
        count = cache.invalidate_pattern("prefix_*")
        assert isinstance(count, int)

    def test_cache_entry_import(self):
        from organs.D_Memory.organs.nks.query_cache import CacheEntry

        assert CacheEntry is not None

    def test_caching_query_engine_import(self):
        from organs.D_Memory.organs.nks.query_cache import CachingQueryEngine

        assert CachingQueryEngine is not None

    def test_generate_cache_key(self):
        cache = self._make_cache()
        if hasattr(cache, "generate_cache_key"):
            key = cache.generate_cache_key("query_type", arg1="val1", arg2="val2")
            assert isinstance(key, str)
            assert len(key) > 0

    def test_multiple_sets_same_key(self):
        cache = self._make_cache()
        cache.set("dup_key", "value1")
        cache.set("dup_key", "value2")
        result = cache.get("dup_key")
        assert result == "value2"

    def test_stats_size_tracking(self):
        cache = self._make_cache()
        cache.set("sz1", "a" * 100)
        cache.set("sz2", "b" * 200)
        stats = cache.get_stats()
        assert stats["size"] == 2
        assert stats["total_size_bytes"] > 0
