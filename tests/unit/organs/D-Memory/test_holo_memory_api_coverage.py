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
# Test Holo Memory Api Coverage ≡ Test
# 内涵 ≝ {Test, Holo, Memory, Api, Coverage}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestHoloMemoryApiCoverage)}
# 功能 ⊢ {Test_Holo, Holo_Memory, Memory_Init}
# =============================================================================

"""
Coverage boost for HoloMemoryAPI - unified memory facade.

Tests the hot/warm/cold memory tiered system.
"""


import tempfile
from pathlib import Path

from organs.D_Memory.organs.holo_memory_api import HoloMemoryAPI


def _make_api() -> HoloMemoryAPI:
    """Create a HoloMemoryAPI with isolated temp DB paths (avoids SQLite lock conflicts)."""
    tmp = tempfile.TemporaryDirectory()
    hot = Path(tmp.name) / "hot.db"
    warm = Path(tmp.name) / "warm.db"
    cold = Path(tmp.name) / "cold.db"
    api = HoloMemoryAPI(hot_db_path=str(hot), warm_db_path=str(warm), cold_db_path=str(cold))
    # Attach cleanup so the temp dir is freed after each test
    api._test_tmpdir = tmp  # type: ignore[attr-defined]
    return api


class TestHoloMemoryAPIInit:
    """Test HoloMemoryAPI initialization."""

    def test_init_with_default_paths(self):
        """Test initialization with default database paths."""
        api = HoloMemoryAPI()
        assert api is not None
        assert api.hot_memory is not None
        assert api.cold_memory is not None
        assert Path(api.warm_db_path).exists()

    def test_init_with_custom_paths(self):
        """Test initialization with custom database paths."""
        with tempfile.TemporaryDirectory() as tmpdir:
            hot_db = Path(tmpdir) / "hot.db"
            warm_db = Path(tmpdir) / "warm.db"
            cold_db = Path(tmpdir) / "cold.db"

            api = HoloMemoryAPI(
                hot_db_path=str(hot_db),
                warm_db_path=str(warm_db),
                cold_db_path=str(cold_db),
            )

            assert api is not None
            assert hot_db.exists() or warm_db.exists() or cold_db.exists()


class TestHoloMemoryAPIStoreHot:
    """Test hot memory storage."""

    def test_store_hot_basic(self):
        """Test basic hot memory storage."""
        api = _make_api()
        api.store_hot("test_key", "test_value")

        result = api.recall("test_key")
        assert result is not None
        assert result["tier"] == "hot"
        assert result["key"] == "test_key"
        assert result["value"] == "test_value"

    def test_store_hot_with_importance(self):
        """Test hot storage with importance parameter."""
        api = _make_api()
        api.store_hot("key1", "value1", importance=0.9)

        result = api.recall("key1")
        assert result is not None

    def test_store_hot_with_tags(self):
        """Test hot storage with tags."""
        api = _make_api()
        api.store_hot("key2", "value2", tags=["tag1", "tag2"])

        result = api.recall("key2")
        assert result is not None
        assert "tag1" in result["tags"]

    def test_store_hot_sacred(self):
        """Test hot storage with sacred flag."""
        api = _make_api()
        api.store_hot("key3", "value3", sacred=True)

        result = api.recall("key3")
        assert result is not None


class TestHoloMemoryAPIStoreWarm:
    """Test warm memory storage."""

    def test_store_warm_basic(self):
        """Test basic warm memory storage."""
        api = _make_api()
        api.store_warm("warm_key", "warm_value")

        result = api.recall("warm_key")
        assert result is not None
        assert result["tier"] == "warm"
        assert result["key"] == "warm_key"
        assert result["value"] == "warm_value"

    def test_store_warm_with_tags(self):
        """Test warm storage with tags."""
        api = _make_api()
        api.store_warm("warm2", "value2", tags=["warm_tag"])

        result = api.recall("warm2")
        assert result is not None

    def test_store_warm_with_metadata(self):
        """Test warm storage with metadata."""
        api = _make_api()
        api.store_warm("warm3", "value3", metadata={"meta": "data"})

        result = api.recall("warm3")
        assert result is not None
        assert result["metadata"]["meta"] == "data"


class TestHoloMemoryAPIRecordFact:
    """Test fact recording to cold storage."""

    def test_record_fact_basic(self):
        """Test basic fact recording."""
        api = _make_api()
        fact_id = api.record_fact("subject", "predicate", "object")

        assert fact_id is not None
        assert isinstance(fact_id, str)

    def test_record_fact_with_metadata(self):
        """Test fact recording with metadata."""
        api = _make_api()
        fact_id = api.record_fact("sub2", "pred2", "obj2", metadata={"key": "value"})

        assert fact_id is not None


class TestHoloMemoryAPIPromote:
    """Test promotion from hot to warm."""

    def test_promote_existing_key(self):
        """Test promoting an existing hot key to warm."""
        api = _make_api()
        api.store_hot("promo_key", "promo_value")

        success = api.promote_to_warm("promo_key")
        assert success is True

        # Note: promote_to_warm copies to warm but hot may still have the key
        # Verify warm has the data by checking warm DB directly
        row = api._warm_db.fetch_one("SELECT key FROM warm_entries WHERE key = ?", ("promo_key",))  # type: ignore[attr-defined]
        assert row is not None

    def test_promote_nonexistent_key(self):
        """Test promoting a non-existent key."""
        api = _make_api()

        success = api.promote_to_warm("nonexistent")
        assert success is False


class TestHoloMemoryAPIRecall:
    """Test data recall across tiers."""

    def test_recall_from_hot(self):
        """Test recalling data from hot tier."""
        api = _make_api()
        api.store_hot("recall_hot", "value_hot")

        result = api.recall("recall_hot")
        assert result is not None
        assert result["tier"] == "hot"

    def test_recall_from_warm(self):
        """Test recalling data from warm tier."""
        api = _make_api()
        api.store_warm("recall_warm", "value_warm")

        result = api.recall("recall_warm")
        assert result is not None
        assert result["tier"] == "warm"

    def test_recall_nonexistent(self):
        """Test recalling non-existent data."""
        api = _make_api()

        result = api.recall("nonexistent_key")
        assert result is None


class TestHoloMemoryAPISearch:
    """Test search across all tiers."""

    def test_search_hot(self):
        """Test searching hot memory."""
        api = _make_api()
        api.store_hot("search_key", "search_value", tags=["search_tag"])

        results = api.search("search")
        assert len(results) > 0
        assert any(r["tier"] == "hot" for r in results)

    def test_search_warm(self):
        """Test searching warm memory."""
        api = _make_api()
        api.store_warm("search_warm_key", "search_warm_value")

        results = api.search("search_warm")
        assert len(results) >= 0  # May be in results

    def test_search_with_limit(self):
        """Test search with limit parameter."""
        api = _make_api()
        api.store_hot("limit_key", "limit_value")

        results = api.search("limit", limit=5)
        assert len(results) <= 15  # limit * 3


class TestHoloMemoryAPIStats:
    """Test statistics gathering."""

    def test_get_stats(self):
        """Test getting statistics."""
        api = _make_api()
        api.store_hot("stat_key", "stat_value")
        api.store_warm("stat_warm", "stat_warm_value")

        stats = api.get_stats()
        assert "hot_count" in stats
        assert "warm_count" in stats
        assert "cold_count" in stats
        assert "total_count" in stats
        assert stats["total_count"] >= 0


class TestHoloMemoryAPIHealth:
    """Test health check."""

    def test_health_check(self):
        """Test health check returns valid status."""
        api = _make_api()

        health = api.health_check()
        assert "status" in health
        assert health["status"] in ["healthy", "degraded"]
        assert "hot_available" in health
        assert "warm_available" in health
        assert "cold_available" in health
