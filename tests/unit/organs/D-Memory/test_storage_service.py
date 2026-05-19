from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: tests/unit
Summary: Contract tests for StorageService sovereignty context projection.
Tags:
  - tests
  - memory
  - storage
  - sovereignty
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Storage Service ≡ Test
# 内涵 ≝ {Test, Storage, Service}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestStorageService)}
# 功能 ⊢ {Test_Storage, Storage_Service, Service_Init}
# =============================================================================



import json

from nucleus.Z_Spore.interfaces.memory_sovereignty import MemorySovereigntyContext
from organs.D_Memory.organs.services.storage_service import StorageService


def test_get_stats_without_context_keeps_storage_shape(tmp_path):
    """Storage stats should remain stable when no sovereignty context is provided."""
    service = StorageService(str(tmp_path / "knowledge"))

    stats = service.get_stats()

    assert "sovereignty_context" not in stats
    assert stats["total_articles"] == 0


def test_get_stats_with_context_projects_sovereignty_view_without_persisting_it(tmp_path):
    """Request-scoped sovereignty context should be returned but not persisted into stats.json."""
    service = StorageService(str(tmp_path / "knowledge"))
    context = MemorySovereigntyContext(
        owner_id="role-architect",
        primary_scope="role-architect",
        role_id="role-architect",
        mount_summary={
            "owner_id": "role-architect",
            "primary_scope": "role-architect",
            "mount_types": ["domain", "runtime"],
        },
    )

    stats = service.get_stats(context=context)

    assert stats["sovereignty_context"]["owner_id"] == "role-architect"
    assert stats["sovereignty_context"]["primary_scope"] == "role-architect"
    assert stats["sovereignty_context"]["mount_summary"]["mount_types"] == ["domain", "runtime"]

    persisted = json.loads((tmp_path / "knowledge" / "_meta" / "stats.json").read_text("utf-8"))
    assert "sovereignty_context" not in persisted


def test_get_stats_with_context_filters_entries_outside_visible_scope(tmp_path):
    """Storage stats should exclude entries outside the visible governance scopes."""
    service = StorageService(str(tmp_path / "knowledge"))
    knowledge_dir = tmp_path / "knowledge"
    meta_dir = knowledge_dir / "_meta"
    meta_dir.mkdir(parents=True, exist_ok=True)
    index_path = meta_dir / "index.json"
    index_path.write_text(
        json.dumps(
            {
                "work-hive/a.md": {
                    "source_type": "github",
                    "category": "work",
                    "tags": ["alpha"],
                    "governance_scope": "work-hive",
                },
                "medical-private/b.md": {
                    "source_type": "ehr",
                    "category": "health",
                    "tags": ["beta"],
                    "governance_scope": "medical-private",
                },
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    context = MemorySovereigntyContext(
        owner_id="role-architect",
        primary_scope="work-hive",
        role_id="role-architect",
        mount_summary={"governance_scopes": ["work-hive", "shared"]},
    )

    stats = service.get_stats(context=context)

    assert stats["total_articles"] == 1
    assert stats["by_source"] == {"github": 1}
    assert stats["by_category"] == {"work": 1}
    assert stats["by_tag"] == {"alpha": 1}
