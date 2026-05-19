from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: '@Architect'
Layer: L3
Constraint: "[!!] TEST_ARCHETYPE_VERSION_MANAGER"
Summary: 'Unit tests for ArchetypeVersionManager semantic versioning.'
Tags:
- test
- genesis
- archetype
- versioning
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Archetype Version Manager ≡ Test
# 内涵 ≝ {Test, Archetype, Version, Manager}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, TestArchetypeVersionManager)}
# 功能 ⊢ {Test_Archetype, Archetype_Version, Version_Init}
# =============================================================================



import threading

import pytest

from organs.D_Genesis.organs.archetype_version_manager import (
    ArchetypeVersionManager,
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

_CONTENT_V1 = {"name": "warrior", "strength": 10, "speed": 5}
_CONTENT_V2 = {"name": "warrior", "strength": 12, "speed": 5, "armor": 3}
_CONTENT_V3 = {"name": "warrior", "strength": 12, "speed": 7, "armor": 3}


def _seeded_manager() -> ArchetypeVersionManager:
    """Return a manager with three patch versions for 'warrior'."""
    mgr = ArchetypeVersionManager()
    mgr.create_version("warrior", _CONTENT_V1, ["Initial warrior archetype"])
    mgr.create_version(
        "warrior", _CONTENT_V2, ["Added armor trait", "Increased strength"], bump="minor"
    )
    mgr.create_version("warrior", _CONTENT_V3, ["Increased speed"], bump="patch")
    return mgr


# ---------------------------------------------------------------------------
# TestCreateVersion
# ---------------------------------------------------------------------------


class TestCreateVersion:
    def test_first_version_is_1_0_0(self) -> None:
        mgr = ArchetypeVersionManager()
        v = mgr.create_version("a", {"k": 1}, ["init"])
        assert v.version == "1.0.0"

    def test_patch_bump(self) -> None:
        mgr = ArchetypeVersionManager()
        mgr.create_version("a", {}, ["init"])
        v2 = mgr.create_version("a", {"x": 1}, ["add x"], bump="patch")
        assert v2.version == "1.0.1"

    def test_minor_bump(self) -> None:
        mgr = ArchetypeVersionManager()
        mgr.create_version("a", {}, ["init"])
        v2 = mgr.create_version("a", {"x": 1}, ["add x"], bump="minor")
        assert v2.version == "1.1.0"

    def test_major_bump(self) -> None:
        mgr = ArchetypeVersionManager()
        mgr.create_version("a", {}, ["init"])
        v2 = mgr.create_version("a", {"x": 1}, ["breaking"], bump="major")
        assert v2.version == "2.0.0"

    def test_invalid_bump_raises(self) -> None:
        mgr = ArchetypeVersionManager()
        with pytest.raises(ValueError, match="Invalid bump"):
            mgr.create_version("a", {}, ["x"], bump="huge")

    def test_parent_version_set(self) -> None:
        mgr = ArchetypeVersionManager()
        v1 = mgr.create_version("a", {}, ["init"])
        v2 = mgr.create_version("a", {"x": 1}, ["add"], bump="patch")
        assert v1.parent_version is None
        assert v2.parent_version == "1.0.0"

    def test_content_hash_deterministic(self) -> None:
        mgr = ArchetypeVersionManager()
        v1 = mgr.create_version("a", {"z": 1, "a": 2}, ["init"])
        mgr2 = ArchetypeVersionManager()
        v2 = mgr2.create_version("b", {"a": 2, "z": 1}, ["init"])
        assert v1.content_hash == v2.content_hash


# ---------------------------------------------------------------------------
# TestGetVersion
# ---------------------------------------------------------------------------


class TestGetVersion:
    def test_get_specific_version(self) -> None:
        mgr = _seeded_manager()
        v = mgr.get_version("warrior", "1.0.0")
        assert v is not None
        assert v.version == "1.0.0"

    def test_get_latest_when_none(self) -> None:
        mgr = _seeded_manager()
        v = mgr.get_version("warrior")
        assert v is not None
        assert v.version == "1.1.1"

    def test_get_nonexistent_version(self) -> None:
        mgr = _seeded_manager()
        assert mgr.get_version("warrior", "9.9.9") is None

    def test_get_nonexistent_archetype(self) -> None:
        mgr = ArchetypeVersionManager()
        assert mgr.get_version("nope") is None


# ---------------------------------------------------------------------------
# TestListVersions
# ---------------------------------------------------------------------------


class TestListVersions:
    def test_list_returns_ordered(self) -> None:
        mgr = _seeded_manager()
        versions = mgr.list_versions("warrior")
        assert [v.version for v in versions] == ["1.0.0", "1.1.0", "1.1.1"]

    def test_list_empty_archetype(self) -> None:
        mgr = ArchetypeVersionManager()
        assert mgr.list_versions("x") == []

    def test_get_latest(self) -> None:
        mgr = _seeded_manager()
        v = mgr.get_latest("warrior")
        assert v is not None
        assert v.version == "1.1.1"


# ---------------------------------------------------------------------------
# TestDiff
# ---------------------------------------------------------------------------


class TestDiff:
    def test_diff_added_removed_modified(self) -> None:
        mgr = _seeded_manager()
        d = mgr.diff("warrior", "1.0.0", "1.1.0")
        assert "armor" in d["added"]
        assert d["removed"] == {}
        assert "strength" in d["modified"]

    def test_diff_nonexistent_raises(self) -> None:
        mgr = _seeded_manager()
        with pytest.raises(KeyError):
            mgr.diff("warrior", "1.0.0", "9.9.9")


# ---------------------------------------------------------------------------
# TestChangelog
# ---------------------------------------------------------------------------


class TestChangelog:
    def test_full_changelog(self) -> None:
        mgr = _seeded_manager()
        log = mgr.get_changelog("warrior")
        assert len(log) == 3
        assert log[0]["version"] == "1.0.0"

    def test_changelog_since(self) -> None:
        mgr = _seeded_manager()
        log = mgr.get_changelog("warrior", since="1.0.0")
        assert len(log) == 2
        assert log[0]["version"] == "1.1.0"


# ---------------------------------------------------------------------------
# TestRollback
# ---------------------------------------------------------------------------


class TestRollback:
    def test_rollback_creates_new_version(self) -> None:
        mgr = _seeded_manager()
        rv = mgr.rollback("warrior", "1.0.0")
        assert rv.version == "1.1.2"
        assert "Rollback to v1.0.0" in rv.changes

    def test_rollback_restores_content(self) -> None:
        mgr = _seeded_manager()
        mgr.rollback("warrior", "1.0.0")
        d = mgr.diff("warrior", "1.0.0", "1.1.2")
        assert d["added"] == {}
        assert d["removed"] == {}
        assert d["modified"] == {}

    def test_rollback_nonexistent_raises(self) -> None:
        mgr = _seeded_manager()
        with pytest.raises(KeyError):
            mgr.rollback("warrior", "9.9.9")


# ---------------------------------------------------------------------------
# TestQuery
# ---------------------------------------------------------------------------


class TestQuery:
    def test_list_archetypes(self) -> None:
        mgr = _seeded_manager()
        mgr.create_version("mage", {"magic": 10}, ["init"])
        arcs = mgr.list_archetypes()
        assert "warrior" in arcs
        assert "mage" in arcs

    def test_get_stats(self) -> None:
        mgr = _seeded_manager()
        stats = mgr.get_stats()
        assert stats["archetype_count"] == 1
        assert stats["total_versions"] == 3
        assert stats["archetypes"]["warrior"]["latest"] == "1.1.1"


# ---------------------------------------------------------------------------
# TestThreadSafety
# ---------------------------------------------------------------------------


class TestThreadSafety:
    def test_concurrent_create(self) -> None:
        mgr = ArchetypeVersionManager()
        errors: list[Exception] = []

        def _worker(i: int) -> None:
            try:
                mgr.create_version(f"arch-{i}", {"v": i}, [f"init {i}"])
            except (OSError, RuntimeError, ValueError) as exc:
                errors.append(exc)

        threads = [threading.Thread(target=_worker, args=(i,)) for i in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join(timeout=5)

        assert not errors
        assert len(mgr.list_archetypes()) == 10
