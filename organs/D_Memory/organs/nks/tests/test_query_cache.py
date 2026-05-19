from __future__ import annotations

import logging
import threading
import time

import pytest

from organs.D_Memory.organs.nks.query_cache import CacheEntry, CachingQueryEngine, QueryCache

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: '@Builder'
Layer: L3
Constraint: "Verify QueryCache meets all requirements"
Summary: "Test suite for QueryCache and CachingQueryEngine"
Tags:
- test
- cache
- nks
Authority: organs/D-Memory/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Query Cache ≡ Test
# 内涵 ≝ {Test, Query, Cache}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestQueryCache)}
# 功能 ⊢ {Test_Query, Query_Cache, Cache_Init}
# =============================================================================

_log = logging.getLogger(__name__)


# Mock classes for testing
class MockEntity:
    def __init__(self, entity_id: str, name: str = "test") -> None:
        self.entity_id = entity_id
        self.name = name
        self.properties = {}


class MockRelation:
    def __init__(self, relation_id: str, source_id: str, target_id: str) -> None:
        self.relation_id = relation_id
        self.source_id = source_id
        self.target_id = target_id
        self.relation_type = "test"
        self.confidence = 1.0


class MockPathNode:
    def __init__(self, entity: object, edge: object = None) -> None:
        self.entity = entity
        self.edge = edge


class MockPathResult:
    def __init__(self, nodes: list) -> None:
        self.nodes = nodes


class MockGraphQueryEngine:
    """Mock GraphQueryEngine for testing."""

    def __init__(self) -> None:
        self.call_count = 0
        self.call_log: list[dict] = []

    def find_paths(self, source_id: str, target_id: str, **kwargs: object) -> list[dict]:
        self.call_count += 1
        self.call_log.append(
            {"method": "find_paths", "args": (source_id, target_id), "kwargs": kwargs}
        )
        # Simulate expensive computation
        time.sleep(0.01)
        return [{"path": [source_id, "middle", target_id], "cost": 10}]

    def find_shortest_path(self, source_id: str, target_id: str, **kwargs: object) -> dict | None:
        self.call_count += 1
        self.call_log.append(
            {"method": "find_shortest_path", "args": (source_id, target_id), "kwargs": kwargs}
        )
        return {"path": [source_id, target_id], "cost": 5}

    def get_call_graph(self, function_id: str, **kwargs: object) -> dict:
        self.call_count += 1
        self.call_log.append({"method": "get_call_graph", "args": (function_id,), "kwargs": kwargs})
        return {function_id: {"callers": [], "callees": []}}

    def get_neighbors(self, entity_id: str, **kwargs: object) -> list:
        self.call_count += 1
        self.call_log.append({"method": "get_neighbors", "args": (entity_id,), "kwargs": kwargs})
        return [(MockEntity("neighbor1"), MockRelation("rel1", entity_id, "neighbor1"))]

    def ping(self) -> bool:
        return True


class TestCacheEntry:
    """Tests for CacheEntry dataclass."""

    def test_cache_entry_creation(self) -> None:
        entry = CacheEntry(
            key="test_key",
            result={"data": "value"},
            created_at=time.time(),
            ttl=300.0,
        )
        assert entry.key == "test_key"
        assert entry.result == {"data": "value"}
        assert entry.ttl == 300.0
        assert entry.access_count == 0

    def test_cache_entry_expired(self) -> None:
        # Create entry with past timestamp
        entry = CacheEntry(
            key="expired_key",
            result={"data": "value"},
            created_at=time.time() - 400,  # 400 seconds ago
            ttl=300.0,
        )
        assert entry.is_expired() is True

    def test_cache_entry_not_expired(self) -> None:
        entry = CacheEntry(
            key="valid_key",
            result={"data": "value"},
            created_at=time.time(),
            ttl=300.0,
        )
        assert entry.is_expired() is False

    def test_cache_entry_touch(self) -> None:
        entry = CacheEntry(
            key="test_key",
            result={"data": "value"},
            created_at=time.time(),
            ttl=300.0,
        )
        original_access_time = entry.last_accessed
        time.sleep(0.01)
        entry.touch()
        assert entry.access_count == 1
        assert entry.last_accessed > original_access_time


class TestQueryCache:
    """Tests for QueryCache class."""

    def test_initialization(self) -> None:
        cache = QueryCache(default_ttl=300.0, max_size=100)
        assert cache.default_ttl == 300.0
        assert cache.max_size == 100
        assert len(cache._cache) == 0

    def test_set_and_get(self) -> None:
        cache = QueryCache()
        cache.set("key1", {"data": "value1"})

        result = cache.get("key1")
        assert result == {"data": "value1"}

    def test_get_nonexistent(self) -> None:
        cache = QueryCache()
        result = cache.get("nonexistent")
        assert result is None
        assert cache._misses == 1

    def test_ttl_expiration(self) -> None:
        cache = QueryCache()
        # Set with 0.1 second TTL
        cache.set("expiring_key", {"data": "value"}, ttl=0.1)

        # Should be available immediately
        assert cache.get("expiring_key") == {"data": "value"}

        # Wait for expiration
        time.sleep(0.15)

        # Should be expired now
        assert cache.get("expiring_key") is None
        assert cache._misses >= 1

    def test_lru_eviction(self) -> None:
        cache = QueryCache(max_size=3)

        # Add 3 entries
        cache.set("key1", {"data": 1})
        cache.set("key2", {"data": 2})
        cache.set("key3", {"data": 3})

        # Access key1 to make it MRU
        cache.get("key1")

        # Add 4th entry - should evict key2 (LRU)
        cache.set("key4", {"data": 4})

        assert cache.get("key1") is not None  # Still exists
        assert cache.get("key2") is None  # Evicted
        assert cache.get("key3") is not None
        assert cache.get("key4") is not None
        assert cache._evictions == 1

    def test_invalidate_all(self) -> None:
        cache = QueryCache()
        cache.set("key1", {"data": 1})
        cache.set("key2", {"data": 2})

        cache.invalidate_all()

        assert cache.get("key1") is None
        assert cache.get("key2") is None
        assert len(cache._cache) == 0

    def test_invalidate_by_entity(self) -> None:
        cache = QueryCache()

        # Create entries with entity tags
        MockEntity("entity_1")
        MockEntity("entity_2")

        cache.set(
            "key1",
            {"data": "value1"},
            entity_tags={"entity_1", "entity_3"},
        )
        cache.set(
            "key2",
            {"data": "value2"},
            entity_tags={"entity_2", "entity_4"},
        )
        cache.set(
            "key3",
            {"data": "value3"},
            entity_tags={"entity_1", "entity_2"},
        )

        # Invalidate by entity_1 - should remove key1 and key3
        invalidated = cache.invalidate(entity_ids=["entity_1"])
        assert invalidated == 2
        assert cache.get("key1") is None
        assert cache.get("key2") is not None
        assert cache.get("key3") is None

    def test_invalidate_by_relation(self) -> None:
        cache = QueryCache()

        cache.set(
            "key1",
            {"data": "value1"},
            relation_tags={"rel_1", "rel_2"},
        )
        cache.set(
            "key2",
            {"data": "value2"},
            relation_tags={"rel_3"},
        )

        # Invalidate by rel_1
        invalidated = cache.invalidate(relation_ids=["rel_1"])
        assert invalidated == 1
        assert cache.get("key1") is None
        assert cache.get("key2") is not None

    def test_invalidate_pattern(self) -> None:
        cache = QueryCache()
        cache.set("paths:abc:def", {"data": 1})
        cache.set("paths:abc:ghi", {"data": 2})
        cache.set("graph:xyz", {"data": 3})

        invalidated = cache.invalidate_pattern("paths:abc")
        assert invalidated == 2
        assert cache.get("paths:abc:def") is None
        assert cache.get("paths:abc:ghi") is None
        assert cache.get("graph:xyz") is not None

    def test_get_stats(self) -> None:
        cache = QueryCache(max_size=100)

        # Add some entries and make requests
        cache.set("key1", {"data": 1})
        cache.set("key2", {"data": 2})
        cache.get("key1")  # Hit
        cache.get("key2")  # Hit
        cache.get("nonexistent")  # Miss

        stats = cache.get_stats()

        assert stats["size"] == 2
        assert stats["max_size"] == 100
        assert stats["hits"] == 2
        assert stats["misses"] == 1
        assert abs(stats["hit_rate"] - 2 / 3) < 0.01
        assert "total_size_bytes" in stats
        assert "default_ttl" in stats

    def test_generate_cache_key(self) -> None:
        cache = QueryCache()

        key1 = cache.generate_cache_key("find_paths", source_id="A", target_id="B")
        key2 = cache.generate_cache_key("find_paths", source_id="A", target_id="B")
        key3 = cache.generate_cache_key("find_paths", source_id="B", target_id="A")

        # Same params should produce same key
        assert key1 == key2
        # Different params should produce different key
        assert key1 != key3

    def test_thread_safety(self) -> None:
        cache = QueryCache()
        errors: list[Exception] = []

        def writer(thread_id: int) -> None:
            try:
                for i in range(50):
                    cache.set(f"thread_{thread_id}_key_{i}", {"data": i})
            except (sqlite3.Error, TypeError, ValueError, RuntimeError) as e:
                errors.append(e)

        def reader(thread_id: int) -> None:
            try:
                for i in range(50):
                    cache.get(f"thread_{thread_id}_key_{i}")
                    cache.get(f"thread_{(thread_id + 1) % 4}_key_{i}")
            except (sqlite3.Error, TypeError, ValueError, RuntimeError) as e:
                errors.append(e)

        threads: list[threading.Thread] = []

        # Start 4 writer threads
        for i in range(4):
            t = threading.Thread(target=writer, args=(i,))
            threads.append(t)
            t.start()

        # Start 4 reader threads
        for i in range(4):
            t = threading.Thread(target=reader, args=(i,))
            threads.append(t)
            t.start()

        # Wait for all threads
        for t in threads:
            t.join()

        assert len(errors) == 0, f"Thread safety errors: {errors}"
        # Should have entries in cache
        assert len(cache._cache) > 0

    def test_dependency_extraction_from_dict(self) -> None:
        """Test dependency extraction handles dict results."""
        cache = QueryCache()

        # Test with regular dict (no special extraction)
        result = {"data": "value", "nested": {"id": "123"}}
        entity_ids, relation_ids = cache._extract_dependencies(result)

        # Dict without entity/relation objects returns empty sets
        assert entity_ids == set()
        assert relation_ids == set()

    def test_dependency_extraction_from_list(self) -> None:
        """Test dependency extraction handles lists."""
        cache = QueryCache()

        # Test with list of entities
        result = [MockEntity("ent_1"), MockEntity("ent_2")]
        entity_ids, relation_ids = cache._extract_dependencies(result)

        # Should extract entity_ids from MockEntity objects
        assert "ent_1" in entity_ids
        assert "ent_2" in entity_ids

    def test_cleanup_expired(self) -> None:
        cache = QueryCache()

        # Add entries with short TTL
        cache.set("exp1", {"data": 1}, ttl=0.05)
        cache.set("exp2", {"data": 2}, ttl=0.05)
        cache.set("long", {"data": 3}, ttl=300)

        # Wait for expiration
        time.sleep(0.1)

        # Trigger cleanup via get
        removed = cache._cleanup_expired()

        assert removed == 2
        assert "exp1" not in cache._cache
        assert "exp2" not in cache._cache
        assert "long" in cache._cache

    def test_memory_efficiency(self) -> None:
        cache = QueryCache(max_size=10)

        # Add entries and check size tracking
        initial_size = cache._total_size_bytes

        large_data = {"key": "x" * 1000}
        cache.set("large", large_data)

        assert cache._total_size_bytes > initial_size

        # Remove and check size decreases
        cache.invalidate_all()
        assert cache._total_size_bytes == 0


class TestCachingQueryEngine:
    """Tests for CachingQueryEngine wrapper."""

    def test_caching_basic(self) -> None:
        mock_engine = MockGraphQueryEngine()
        cache = QueryCache()
        engine = CachingQueryEngine(mock_engine, cache)

        # First call should execute
        result1 = engine.find_paths("A", "B", max_depth=3)
        assert mock_engine.call_count == 1

        # Second call should use cache
        result2 = engine.find_paths("A", "B", max_depth=3)
        assert mock_engine.call_count == 1  # No new call
        assert result1 == result2

    def test_caching_different_params(self) -> None:
        mock_engine = MockGraphQueryEngine()
        cache = QueryCache()
        engine = CachingQueryEngine(mock_engine, cache)

        engine.find_paths("A", "B", max_depth=3)
        engine.find_paths("A", "B", max_depth=5)  # Different params
        engine.find_paths("A", "C", max_depth=3)  # Different target

        assert mock_engine.call_count == 3

    def test_cache_bypass(self) -> None:
        mock_engine = MockGraphQueryEngine()
        cache = QueryCache()
        engine = CachingQueryEngine(mock_engine, cache)

        # First call
        engine.find_paths("A", "B", max_depth=3)
        assert mock_engine.call_count == 1

        # Bypass cache - should execute again
        engine.find_paths("A", "B", max_depth=3, bypass_cache=True)
        assert mock_engine.call_count == 2

    def test_ttl_per_query_type(self) -> None:
        mock_engine = MockGraphQueryEngine()
        cache = QueryCache()
        CachingQueryEngine(mock_engine, cache)

        # Check TTL configuration exists
        assert "find_paths" in CachingQueryEngine.TTL_CONFIG
        assert "get_neighbors" in CachingQueryEngine.TTL_CONFIG

        # Different query types may have different TTLs
        assert (
            CachingQueryEngine.TTL_CONFIG["find_paths"]
            >= CachingQueryEngine.TTL_CONFIG["get_neighbors"]
        )

    def test_invalidation_integration(self) -> None:
        mock_engine = MockGraphQueryEngine()
        cache = QueryCache()
        engine = CachingQueryEngine(mock_engine, cache)

        # Execute and cache
        result = engine.find_paths("A", "B", max_depth=3)
        assert mock_engine.call_count == 1

        # Manually add entity tags to cache for testing
        cache_key = cache.generate_cache_key(
            "find_paths",
            source_id="A",
            target_id="B",
            max_depth=3,
            relation_types=None,
            max_paths=10,
        )
        cache.set(cache_key, result, entity_tags={"A", "B"})

        # Invalidate entity - should work now
        engine.invalidate_entity("A")

        # Should re-execute after invalidation
        engine.find_paths("A", "B", max_depth=3)
        assert mock_engine.call_count == 2

    def test_performance_improvement(self) -> None:
        """Verify that caching provides measurable performance improvement."""
        mock_engine = MockGraphQueryEngine()
        cache = QueryCache()
        engine = CachingQueryEngine(mock_engine, cache)

        # First call (cache miss)
        start = time.time()
        engine.find_paths("A", "B", max_depth=3)
        first_call_time = time.time() - start

        # Second call (cache hit)
        start = time.time()
        engine.find_paths("A", "B", max_depth=3)
        second_call_time = time.time() - start

        # Cache hit should be significantly faster
        # (at least 5x faster since mock has 0.01s sleep)
        assert second_call_time < first_call_time / 2

    def test_get_cache_stats(self) -> None:
        mock_engine = MockGraphQueryEngine()
        cache = QueryCache()
        engine = CachingQueryEngine(mock_engine, cache)

        engine.find_paths("A", "B")
        engine.find_paths("A", "B")  # Cache hit
        engine.find_paths("C", "D")  # Cache miss

        stats = engine.get_cache_stats()
        assert stats["hits"] >= 1
        assert stats["misses"] >= 1

    def test_ping(self) -> None:
        mock_engine = MockGraphQueryEngine()
        cache = QueryCache()
        engine = CachingQueryEngine(mock_engine, cache)

        assert engine.ping() is True


class TestCacheKeyGeneration:
    """Tests for cache key generation consistency."""

    def test_key_consistency(self) -> None:
        cache = QueryCache()

        # Same params should always generate same key
        key1 = cache._generate_key("find_paths", {"source": "A", "target": "B", "depth": 3})
        key2 = cache._generate_key("find_paths", {"source": "A", "target": "B", "depth": 3})
        assert key1 == key2

        # Different order should produce same key (sorted)
        key3 = cache._generate_key("find_paths", {"depth": 3, "target": "B", "source": "A"})
        assert key1 == key3

    def test_key_uniqueness(self) -> None:
        cache = QueryCache()

        # Different params should produce different keys
        key1 = cache._generate_key("find_paths", {"source": "A", "target": "B"})
        key2 = cache._generate_key("find_paths", {"source": "A", "target": "C"})
        key3 = cache._generate_key("get_neighbors", {"source": "A", "target": "B"})

        assert key1 != key2
        assert key1 != key3


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
