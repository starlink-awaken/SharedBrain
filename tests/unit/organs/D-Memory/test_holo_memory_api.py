from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 0.0.1
Owner: '@Forge'
Layer: L3
Domain: D-Memory
Summary: 'Unit tests for HoloMemoryAPI hot/warm/cold tier orchestration'
Tags: [test, memory, holo, api, p17]
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Holo Memory Api ≡ Test
# 内涵 ≝ {Test, Holo, Memory, Api}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestHoloMemoryApi)}
# 功能 ⊢ {Test_Holo, Holo_Memory, Memory_Init}
# =============================================================================



import pytest

from organs.D_Memory.organs.holo_memory_api import HoloMemoryAPI


@pytest.fixture()
def api(tmp_path) -> HoloMemoryAPI:
    return HoloMemoryAPI(
        hot_db_path=str(tmp_path / "hot.db"),
        warm_db_path=str(tmp_path / "warm.db"),
        cold_db_path=str(tmp_path / "cold.db"),
    )


def test_store_hot_and_recall_from_hot_tier(api: HoloMemoryAPI):
    api.store_hot("session.note", "remember this", tags=["note"])

    result = api.recall("session.note")

    assert result is not None
    assert result["tier"] == "hot"
    assert result["value"] == "remember this"
    assert result["tags"] == ["note"]


def test_promote_to_warm_allows_fallback_after_hot_forget(api: HoloMemoryAPI):
    api.store_hot("draft", "v1", tags=["draft"])

    promoted = api.promote_to_warm("draft")
    api.hot_memory.forget("draft")

    result = api.recall("draft")

    assert promoted is True
    assert result is not None
    assert result["tier"] == "warm"
    assert result["value"] == "v1"
    assert result["tags"] == ["draft"]


def test_store_warm_persists_across_instances(tmp_path):
    first = HoloMemoryAPI(
        hot_db_path=str(tmp_path / "hot.db"),
        warm_db_path=str(tmp_path / "warm.db"),
        cold_db_path=str(tmp_path / "cold.db"),
    )
    first.store_warm("profile", "persistent")

    second = HoloMemoryAPI(
        hot_db_path=str(tmp_path / "hot.db"),
        warm_db_path=str(tmp_path / "warm.db"),
        cold_db_path=str(tmp_path / "cold.db"),
    )

    result = second.recall("profile")

    assert result is not None
    assert result["tier"] == "warm"
    assert result["value"] == "persistent"


def test_record_cold_fact_and_search_returns_cold_hit(api: HoloMemoryAPI):
    api.record_fact("agent", "knows", "phoenix", metadata={"source": "unit"})

    hits = api.search("phoenix")

    assert hits
    cold_hits = [hit for hit in hits if hit["tier"] == "cold"]
    assert cold_hits
    assert cold_hits[0]["subject"] == "agent"
    assert cold_hits[0]["object"] == "phoenix"


def test_stats_track_each_tier(api: HoloMemoryAPI):
    api.store_hot("hot-key", "alpha")
    api.store_warm("warm-key", "beta")
    api.record_fact("cold-sub", "mentions", "gamma")

    stats = api.get_stats()

    assert stats["hot_count"] == 1
    assert stats["warm_count"] == 1
    assert stats["cold_count"] == 1
    assert stats["total_count"] == 3
