from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: tests/unit
Summary: Contract tests for SearchService sovereignty context projection.
Tags:
  - tests
  - memory
  - search
  - sovereignty
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Search Service ≡ Test
# 内涵 ≝ {Test, Search, Service}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestSearchService)}
# 功能 ⊢ {Test_Search, Search_Service, Service_Init}
# =============================================================================



from nucleus.Z_Spore.interfaces.memory_sovereignty import MemorySovereigntyContext
from organs.D_Memory.organs.services.search_service import SearchService


def test_search_without_context_keeps_result_shape(tmp_path):
    """Search results should stay list-shaped when no sovereignty context is provided."""
    service = SearchService(str(tmp_path / "knowledge"), str(tmp_path / "vectors"))
    service._bm25_search = lambda query, top_k: [{"path": "a.md", "score": 1.0}]  # noqa: SLF001

    results = service.search("alpha", search_type="bm25")

    assert isinstance(results, list)
    assert results[0]["path"] == "a.md"
    assert "sovereignty_context" not in results[0]


def test_search_with_context_projects_sovereignty_view(tmp_path):
    """Search service should project request-scoped sovereignty context into results."""
    service = SearchService(str(tmp_path / "knowledge"), str(tmp_path / "vectors"))
    service._bm25_search = lambda query, top_k: [{"path": "a.md", "score": 1.0}]  # noqa: SLF001
    context = MemorySovereigntyContext(
        owner_id="role-search",
        primary_scope="role-search",
        role_id="role-search",
        mount_summary={
            "owner_id": "role-search",
            "primary_scope": "role-search",
            "mount_types": ["domain", "runtime"],
        },
    )

    results = service.search("alpha", search_type="bm25", context=context)

    assert results[0]["sovereignty_context"]["owner_id"] == "role-search"
    assert results[0]["sovereignty_context"]["mount_summary"]["mount_types"] == [
        "domain",
        "runtime",
    ]


def test_search_with_context_filters_results_outside_visible_scope(tmp_path):
    """Search results outside the visible sovereignty scopes should be filtered out."""
    service = SearchService(str(tmp_path / "knowledge"), str(tmp_path / "vectors"))
    service._bm25_search = lambda query, top_k: [  # noqa: SLF001
        {"path": "work-hive/a.md", "score": 1.0, "governance_scope": "work-hive"},
        {
            "path": "medical-private/b.md",
            "score": 0.9,
            "governance_scope": "medical-private",
        },
    ]
    context = MemorySovereigntyContext(
        owner_id="role-search",
        primary_scope="work-hive",
        role_id="role-search",
        mount_summary={
            "owner_id": "role-search",
            "primary_scope": "work-hive",
            "governance_scopes": ["work-hive", "shared"],
        },
    )

    results = service.search("alpha", search_type="bm25", context=context)

    assert [result["path"] for result in results] == ["work-hive/a.md"]
