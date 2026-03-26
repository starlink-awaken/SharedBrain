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

from __future__ import annotations

import json

from nucleus.interfaces.memory_sovereignty import MemorySovereigntyContext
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
