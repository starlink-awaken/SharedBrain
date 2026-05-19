from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 0.0.1
Owner: '@Forge'
Layer: L3
Domain: D-Memory
Summary: 'P17 integration tests — HoloMemoryAPI three-tier memory lifecycle'
Tags: [test, integration, p17, memory, holo]
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test P17 Holo Memory Integration ≡ Test
# 内涵 ≝ {Test, P17, Holo, Memory, Integration}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestP17HoloMemoryIntegration)}
# 功能 ⊢ {Test_P17, P17_Holo, Holo_Init}
# =============================================================================



from organs.D_Memory.organs.holo_memory_api import HoloMemoryAPI


def test_cross_tier_lifecycle_promotes_and_recalls_from_warm(tmp_path):
    api = HoloMemoryAPI(
        hot_db_path=str(tmp_path / "hot.db"),
        warm_db_path=str(tmp_path / "warm.db"),
        cold_db_path=str(tmp_path / "cold.db"),
    )
    api.store_hot("journey.goal", "Project Phoenix", tags=["journey"])

    assert api.promote_to_warm("journey.goal") is True
    assert api.record_fact("journey.goal", "supports", "Project Phoenix") is not None

    api.hot_memory.forget("journey.goal")
    recalled = api.recall("journey.goal")
    hits = api.search("Project Phoenix")

    assert recalled is not None
    assert recalled["tier"] == "warm"
    assert recalled["value"] == "Project Phoenix"
    assert {"warm", "cold"}.issubset({hit["tier"] for hit in hits})


def test_search_merges_hits_from_hot_warm_and_cold(tmp_path):
    api = HoloMemoryAPI(
        hot_db_path=str(tmp_path / "hot.db"),
        warm_db_path=str(tmp_path / "warm.db"),
        cold_db_path=str(tmp_path / "cold.db"),
    )
    api.store_hot("hot.phoenix", "phoenix hot data")
    api.store_warm("warm.phoenix", "phoenix warm data")
    api.record_fact("phoenix", "state", "cold memory")

    hits = api.search("phoenix")

    tiers = {hit["tier"] for hit in hits}
    assert {"hot", "warm", "cold"}.issubset(tiers)
