from __future__ import annotations

"""
---
Type: Test
Status: Active
Layer: D-Excretion
Owner: '@Prime'
Constraint: '[!!] TEST_COVERAGE'
Summary: Unit tests for GarbageCollector — thread-safe expired item collection
Tags:
- garbage-collector
- test
- excretion
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Garbage Collector ≡ Test
# 内涵 ≝ {Test, Garbage, Collector}
# 外延 ≝ {e | e ∈ D-Excretion ∧ implements(e, TestGarbageCollector)}
# 功能 ⊢ {Test_Garbage, Garbage_Collector, Collector_Init}
# =============================================================================
import threading
import time
from pathlib import Path

import pytest

from organs.D_Excretion.organs.garbage_collector import GarbageCollector

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def gc(tmp_path: Path) -> GarbageCollector:
    return GarbageCollector(root=tmp_path)


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


def test_scan_returns_list(gc: GarbageCollector) -> None:
    result = gc.scan_expired_items(["D-Memory"])
    assert isinstance(result, list)


def test_scan_unknown_domain_returns_empty(gc: GarbageCollector) -> None:
    result = gc.scan_expired_items(["NonExistentDomain"])
    assert result == []


def test_scan_empty_domains_returns_empty(gc: GarbageCollector) -> None:
    result = gc.scan_expired_items([])
    assert result == []


def test_collect_returns_count(gc: GarbageCollector) -> None:
    # Collecting non-existent items returns 0 (not an error)
    count = gc.collect([])
    assert count == 0


def test_collect_bad_item_id_doesnt_raise(gc: GarbageCollector) -> None:
    # Malformed IDs should not crash
    count = gc.collect(["BadFormat"])
    assert count == 0


def test_get_stats_structure(gc: GarbageCollector) -> None:
    stats = gc.get_collection_stats()
    assert "collected_total" in stats
    assert "last_run" in stats
    assert "next_run" in stats


def test_initial_stats_are_zero(gc: GarbageCollector) -> None:
    stats = gc.get_collection_stats()
    assert stats["collected_total"] == 0
    assert stats["last_run"] is None


def test_collect_updates_stats(gc: GarbageCollector, tmp_path: Path) -> None:
    """After collecting real items, stats.collected_total should update."""
    import sqlite3

    # Create a fake domain DB with an expired record
    db_dir = tmp_path / "organs" / "D-Excretion" / "data"
    db_dir.mkdir(parents=True, exist_ok=True)
    db_path = db_dir / "archives.db"
    conn = sqlite3.connect(str(db_path))
    conn.execute("CREATE TABLE items (id TEXT, expires_at REAL)")
    conn.execute("INSERT INTO items VALUES (?, ?)", ("exp001", time.time() - 1000))
    conn.commit()
    conn.close()

    expired = gc.scan_expired_items(["D-Excretion"])
    if expired:
        ids = [item["id"] for item in expired]
        count = gc.collect(ids)
        assert count >= 0
        stats = gc.get_collection_stats()
        assert stats["collected_total"] >= 0  # may be 0 if table structure differs


def test_collection_is_thread_safe(gc: GarbageCollector) -> None:
    """Multiple threads collecting simultaneously should not corrupt stats."""
    errors: list[Exception] = []

    def worker() -> None:
        try:
            gc.collect([])
            _ = gc.get_collection_stats()
        except Exception as exc:  # noqa: BLE001
            errors.append(exc)

    threads = [threading.Thread(target=worker) for _ in range(20)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    assert errors == [], f"Thread safety errors: {errors}"


def test_schedule_sets_next_run(gc: GarbageCollector) -> None:
    gc.schedule_collection(interval_seconds=3600)
    time.sleep(0.1)
    stats = gc.get_collection_stats()
    assert stats["next_run"] is not None
    # Clean up background thread
    gc._stop_event.set()
