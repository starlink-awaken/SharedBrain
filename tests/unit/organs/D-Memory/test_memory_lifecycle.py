from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Summary: Integration tests for Memory Lifecycle Engine.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Memory Lifecycle ≡ Test
# 内涵 ≝ {Test, Memory, Lifecycle}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestMemoryLifecycle)}
# 功能 ⊢ {Test_Memory, Memory_Lifecycle, Lifecycle_Init}
# =============================================================================



import os
import time

import pytest

from organs.D_Memory.organs.archiver import MemoryArchiver
from organs.D_Memory.organs.context_compressor import ContextCompressor, MemoryEntry
from organs.D_Memory.organs.fact_graph import FactGraph, reset_graph
from organs.D_Memory.organs.lifecycle_engine import ActiveConsolidator
from organs.D_Memory.organs.memory_lifecycle import (
    LifecycleConfig,
    MemoryLifecycleManager,
)


class TestMemoryLifecycle:
    @pytest.fixture
    def graph(self, tmp_path):
        db_path = str(tmp_path / "test_fact_graph.db")
        os.environ["BOS_ROOT"] = str(tmp_path)
        reset_graph()
        g = FactGraph(db_path=db_path)
        return g

    def test_decay_and_forgetting(self, graph):
        """测试记忆衰减与遗忘。"""
        # 添加一条极其不重要且古老的事实
        fact_id = graph.add_fact("old", "is", "useless", metadata={"importance": 0.05})

        # 模拟时间流逝（修改 timestamp）
        with graph._get_connection() as conn:
            # 设为 30 天前
            old_ts = time.time() - (30 * 24 * 3600)
            conn.execute("UPDATE fact_triples SET timestamp = ? WHERE id = ?", (old_ts, fact_id))
            conn.commit()

        consolidator = ActiveConsolidator(graph=graph)
        stats = consolidator.scan_and_process()

        assert stats["forgotten"] == 1
        assert len(graph.query(sub="old")) == 0

    def test_consolidation_and_archiving(self, graph):
        """测试记忆固化与归档。"""
        # 添加一条非常重要且频繁访问的事实
        fact_id = graph.add_fact("core", "is", "vital")
        for _ in range(10):
            graph.record_access(fact_id)

        consolidator = ActiveConsolidator(graph=graph)
        # 强制设置较高的初始重要性以触发固化
        with graph._get_connection() as conn:
            conn.execute("UPDATE fact_triples SET importance = 5.0 WHERE id = ?", (fact_id,))
            conn.commit()

        stats = consolidator.scan_and_process()
        assert stats["consolidated"] == 1

        # 验证 metadata
        fact = graph.query(sub="core")[0]
        import json

        meta = json.loads(fact["metadata"])
        assert meta["consolidated"] is True

        # 运行归档
        archiver = MemoryArchiver(graph=graph)
        count = archiver.archive_consolidated()

        assert count == 1
        assert len(graph.query(sub="core")) == 0

        # 验证归档目录
        archive_files = os.listdir(archiver.archive_dir)
        assert len(archive_files) > 0
        assert any("cold_memory" in f for f in archive_files)

    def test_lifecycle_updates_preserve_fts_searchability(self, graph):
        """更新时间戳/访问计数后，FTS 索引仍应保持可检索。"""
        fact_id = graph.add_fact("searchable", "contains", "raretokenfts")

        with graph._get_connection() as conn:
            conn.execute(
                "UPDATE fact_triples SET timestamp = ? WHERE id = ?",
                (time.time() - 60, fact_id),
            )
            conn.commit()

        graph.record_access(fact_id)

        results = graph.fts_search("raretokenfts")
        assert any(result["id"] == fact_id for result in results)


# ---------------------------------------------------------------------------
# MemoryLifecycleManager tests
# ---------------------------------------------------------------------------
NOW = 1_700_000_000.0


def _entry(
    content: str = "hello world",
    age: float = 0.0,
    access_count: int = 0,
    tags: list[str] | None = None,
) -> MemoryEntry:
    """Build a ``MemoryEntry`` whose timestamp is *age* seconds before ``NOW``."""
    return MemoryEntry(
        content=content,
        timestamp=NOW - age,
        access_count=access_count,
        tags=tags or [],
    )


@pytest.fixture
def mgr() -> MemoryLifecycleManager:
    """Return a lifecycle manager with default config."""
    return MemoryLifecycleManager(
        config=LifecycleConfig(),
        compressor=ContextCompressor(),
    )


class TestLifecycleAdd:
    def test_add_places_entry_in_hot(self, mgr: MemoryLifecycleManager) -> None:
        entry = _entry(content="new fact")
        mgr.add(entry)
        assert mgr.get_tier("hot") == [entry]
        assert mgr.get_tier("warm") == []

    def test_add_multiple(self, mgr: MemoryLifecycleManager) -> None:
        for i in range(5):
            mgr.add(_entry(content=f"item {i}"))
        assert len(mgr.get_tier("hot")) == 5


class TestLifecycleTick:
    def test_recent_stays_hot(self, mgr: MemoryLifecycleManager) -> None:
        mgr.add(_entry(age=60.0))
        mgr.tick(now=NOW)
        assert len(mgr.get_tier("hot")) == 1

    def test_old_entry_moves_to_warm(self, mgr: MemoryLifecycleManager) -> None:
        mgr.add(_entry(age=600.0))  # 10 min — past hot TTL
        mgr.tick(now=NOW)
        assert len(mgr.get_tier("warm")) == 1
        assert len(mgr.get_tier("hot")) == 0

    def test_very_old_entry_moves_to_cold(self, mgr: MemoryLifecycleManager) -> None:
        mgr.add(_entry(age=3600.0))  # 1 hour — past warm TTL
        mgr.tick(now=NOW)
        assert len(mgr.get_tier("cold")) == 1

    def test_ancient_entry_moves_to_archive(self, mgr: MemoryLifecycleManager) -> None:
        mgr.add(_entry(age=10000.0))  # past cold TTL
        mgr.tick(now=NOW)
        assert len(mgr.get_tier("archive")) == 1

    def test_mixed_entries_sorted_correctly(self, mgr: MemoryLifecycleManager) -> None:
        mgr.add(_entry(content="hot", age=60.0))
        mgr.add(_entry(content="warm", age=600.0))
        mgr.add(_entry(content="cold", age=3600.0))
        mgr.add(_entry(content="archive", age=10000.0))
        mgr.tick(now=NOW)
        assert len(mgr.get_tier("hot")) == 1
        assert len(mgr.get_tier("warm")) == 1
        assert len(mgr.get_tier("cold")) == 1
        assert len(mgr.get_tier("archive")) == 1

    def test_tick_does_not_touch_archive(self, mgr: MemoryLifecycleManager) -> None:
        """Archived entries are NOT reclassified by tick."""
        entry = _entry(age=10000.0)
        mgr.add(entry)
        mgr.tick(now=NOW)  # moves to archive
        assert len(mgr.get_tier("archive")) == 1

        mgr.tick(now=NOW)  # second tick should leave archive alone
        assert len(mgr.get_tier("archive")) == 1


class TestAccessCountPromotion:
    def test_high_access_keeps_entry_hot(self, mgr: MemoryLifecycleManager) -> None:
        entry = _entry(age=3600.0, access_count=5)
        mgr.add(entry)
        mgr.tick(now=NOW)
        assert len(mgr.get_tier("hot")) == 1

    def test_low_access_does_not_promote(self, mgr: MemoryLifecycleManager) -> None:
        entry = _entry(age=3600.0, access_count=2)
        mgr.add(entry)
        mgr.tick(now=NOW)
        assert len(mgr.get_tier("hot")) == 0


class TestCompactWarm:
    def test_compact_summarises_entries(self, mgr: MemoryLifecycleManager) -> None:
        for i in range(5):
            mgr.add(_entry(content=f"warm item {i}", age=600.0))
        mgr.tick(now=NOW)
        assert len(mgr.get_tier("warm")) == 5

        mgr.compact_warm(token_budget=5)
        warm = mgr.get_tier("warm")
        assert len(warm) == 1
        assert "[summary]" in warm[0].content

    def test_compact_noop_within_budget(self, mgr: MemoryLifecycleManager) -> None:
        mgr.add(_entry(content="short", age=600.0))
        mgr.tick(now=NOW)
        mgr.compact_warm(token_budget=1000)
        assert len(mgr.get_tier("warm")) == 1
        assert "[summary]" not in mgr.get_tier("warm")[0].content

    def test_compact_empty_warm(self, mgr: MemoryLifecycleManager) -> None:
        mgr.compact_warm(token_budget=10)
        assert mgr.get_tier("warm") == []


class TestArchiveCold:
    def test_archive_moves_cold_entries(self, mgr: MemoryLifecycleManager) -> None:
        mgr.add(_entry(age=3600.0))
        mgr.tick(now=NOW)
        assert len(mgr.get_tier("cold")) == 1

        mgr.archive_cold()
        assert len(mgr.get_tier("cold")) == 0
        assert len(mgr.get_tier("archive")) == 1

    def test_archive_noop_when_empty(self, mgr: MemoryLifecycleManager) -> None:
        mgr.archive_cold()
        assert mgr.stats()["archive"] == 0


class TestEvictArchived:
    def test_evicts_old_entries(self, mgr: MemoryLifecycleManager) -> None:
        entry = _entry(age=200_000.0)
        mgr._tiers["archive"].append(entry)
        evicted = mgr.evict_archived(max_age=100_000.0)
        assert evicted == 1
        assert mgr.get_tier("archive") == []

    def test_keeps_recent_archived(self, mgr: MemoryLifecycleManager) -> None:
        entry = MemoryEntry(content="recent archive", timestamp=time.time())
        mgr._tiers["archive"].append(entry)
        evicted = mgr.evict_archived(max_age=100_000.0)
        assert evicted == 0
        assert len(mgr.get_tier("archive")) == 1


class TestStats:
    def test_empty_stats(self, mgr: MemoryLifecycleManager) -> None:
        assert mgr.stats() == {"hot": 0, "warm": 0, "cold": 0, "archive": 0}

    def test_correct_counts(self, mgr: MemoryLifecycleManager) -> None:
        mgr.add(_entry(content="hot", age=60.0))
        mgr.add(_entry(content="warm", age=600.0))
        mgr.add(_entry(content="cold1", age=3600.0))
        mgr.add(_entry(content="cold2", age=5000.0))
        mgr.tick(now=NOW)
        st = mgr.stats()
        assert st["hot"] == 1
        assert st["warm"] == 1
        assert st["cold"] == 2


class TestFullLifecycle:
    def test_add_tick_compact_archive_evict(self) -> None:
        """End-to-end: add → tick → compact → archive → evict."""
        cfg = LifecycleConfig(
            hot_ttl_seconds=10.0,
            warm_ttl_seconds=60.0,
            cold_ttl_seconds=300.0,
            archive_after_seconds=600.0,
        )
        mgr = MemoryLifecycleManager(config=cfg, compressor=ContextCompressor())

        # 1. add entries with varying ages
        mgr.add(_entry(content="recent", age=5.0))
        mgr.add(_entry(content="mid1", age=30.0))
        mgr.add(_entry(content="mid2", age=45.0))
        mgr.add(_entry(content="old", age=200.0))
        mgr.add(_entry(content="ancient", age=500.0))

        # 2. tick — classify
        mgr.tick(now=NOW)
        assert mgr.stats()["hot"] == 1
        assert mgr.stats()["warm"] == 2
        assert mgr.stats()["cold"] == 1
        assert mgr.stats()["archive"] == 1

        # 3. compact warm entries
        mgr.compact_warm(token_budget=1)
        assert len(mgr.get_tier("warm")) == 1
        assert "[summary]" in mgr.get_tier("warm")[0].content

        # 4. archive cold
        mgr.archive_cold()
        assert mgr.stats()["cold"] == 0
        assert mgr.stats()["archive"] == 2

        # 5. evict very old archived entries
        evicted = mgr.evict_archived(max_age=1.0)
        assert evicted == 2
        assert mgr.stats()["archive"] == 0


class TestConfigOverrides:
    def test_custom_ttl(self) -> None:
        cfg = LifecycleConfig(hot_ttl_seconds=10.0, warm_ttl_seconds=20.0, cold_ttl_seconds=30.0)
        mgr = MemoryLifecycleManager(config=cfg, compressor=ContextCompressor())
        mgr.add(_entry(age=15.0))
        mgr.tick(now=NOW)
        assert mgr.stats()["warm"] == 1

    def test_custom_access_floor(self) -> None:
        cfg = LifecycleConfig(access_count_hot_floor=10)
        mgr = MemoryLifecycleManager(config=cfg, compressor=ContextCompressor())
        mgr.add(_entry(age=3600.0, access_count=5))
        mgr.tick(now=NOW)
        # access_count=5 < floor=10 → not promoted to hot
        assert mgr.stats()["hot"] == 0

    def test_max_entries_enforced(self) -> None:
        cfg = LifecycleConfig(max_entries=5)
        mgr = MemoryLifecycleManager(config=cfg, compressor=ContextCompressor())
        # Pre-fill archive with 4 entries
        for i in range(4):
            mgr._tiers["archive"].append(_entry(content=f"archived {i}", age=float(i + 1)))
        # Adding 2 more pushes total to 6 → evict 1 oldest archive
        mgr.add(_entry(content="hot1"))
        mgr.add(_entry(content="hot2"))
        total = sum(mgr.stats().values())
        assert total <= 5
