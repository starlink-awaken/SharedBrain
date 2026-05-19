from __future__ import annotations

"""
---
Type: Test
Status: Active
Layer: D-Excretion
Owner: '@Prime'
Constraint: '[!!] TEST_COVERAGE'
Summary: Unit tests for ArchiveManager — SQLite-backed archive store
Tags:
- archive
- test
- excretion
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Archive Manager ≡ Test
# 内涵 ≝ {Test, Archive, Manager}
# 外延 ≝ {e | e ∈ D-Excretion ∧ implements(e, TestArchiveManager)}
# 功能 ⊢ {Test_Archive, Archive_Manager, Manager_Init}
# =============================================================================
import time
from pathlib import Path

import pytest

from organs.D_Excretion.organs.archive_manager import ArchiveManager

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def db_path(tmp_path: Path) -> Path:
    return tmp_path / "test_archives.db"


@pytest.fixture
def am(db_path: Path) -> ArchiveManager:
    return ArchiveManager(db_path=db_path)


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


class TestArchiveManagerInit:
    def test_db_file_created(self, db_path: Path) -> None:
        ArchiveManager(db_path=db_path)
        assert db_path.exists()

    def test_default_list_is_empty(self, am: ArchiveManager) -> None:
        assert am.list_archives() == []


class TestArchive:
    def test_archive_and_retrieve_string(self, am: ArchiveManager) -> None:
        am.archive("k1", "hello")
        assert am.retrieve("k1") == "hello"

    def test_archive_and_retrieve_dict(self, am: ArchiveManager) -> None:
        payload = {"a": 1, "b": [1, 2, 3]}
        am.archive("k2", payload)
        assert am.retrieve("k2") == payload

    def test_retrieve_missing_key_returns_none(self, am: ArchiveManager) -> None:
        assert am.retrieve("does-not-exist") is None

    def test_overwrite_existing_key(self, am: ArchiveManager) -> None:
        am.archive("k3", "first")
        am.archive("k3", "second")
        assert am.retrieve("k3") == "second"

    def test_archive_with_ttl_accessible_before_expiry(self, am: ArchiveManager) -> None:
        am.archive("k4", "temporary", ttl=60)
        assert am.retrieve("k4") == "temporary"

    def test_archive_with_expired_ttl_returns_none(self, am: ArchiveManager) -> None:
        am.archive("k5", "gone", ttl=0.001)
        time.sleep(0.05)
        assert am.retrieve("k5") is None

    def test_archive_no_ttl_never_expires(self, am: ArchiveManager) -> None:
        am.archive("k6", "permanent")
        entries = am.list_archives()
        entry = next(e for e in entries if e["key"] == "k6")
        assert entry["expires"] is None


class TestListArchives:
    def test_lists_all_entries(self, am: ArchiveManager) -> None:
        am.archive("a", 1)
        am.archive("b", 2)
        keys = {e["key"] for e in am.list_archives()}
        assert keys == {"a", "b"}

    def test_expired_flag_set_correctly(self, am: ArchiveManager) -> None:
        am.archive("exp", "data", ttl=0.001)
        time.sleep(0.05)
        entries = am.list_archives()
        entry = next(e for e in entries if e["key"] == "exp")
        assert entry["expired"] is True


class TestPurgeExpired:
    def test_purge_removes_expired_entries(self, am: ArchiveManager) -> None:
        am.archive("p1", "x", ttl=0.001)
        am.archive("p2", "y", ttl=0.001)
        am.archive("p3", "z")  # no expiry
        time.sleep(0.05)
        removed = am.purge_expired()
        assert removed == 2
        assert am.retrieve("p3") == "z"

    def test_purge_returns_zero_when_nothing_expired(self, am: ArchiveManager) -> None:
        am.archive("q1", "v", ttl=3600)
        assert am.purge_expired() == 0


class TestDelete:
    def test_explicit_delete(self, am: ArchiveManager) -> None:
        am.archive("del1", "value")
        result = am.delete("del1")
        assert result is True
        assert am.retrieve("del1") is None

    def test_delete_missing_key_returns_false(self, am: ArchiveManager) -> None:
        assert am.delete("nonexistent") is False
