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
# Test Retro Dna Persister ≡ Test
# 内涵 ≝ {Test, Retro, Dna, Persister}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, TestRetroDnaPersister)}
# 功能 ⊢ {Test_Retro, Retro_Dna, Dna_Init}
# =============================================================================

# ---
# domain: D-Genesis
# layer: test
# status: active
# ---

import os
import threading
import time

import pytest

from organs.D_Genesis.organs.retro_dna_persister import ArchetypeRecord, RetroDNAPersister


def _make_record(
    aid: str = "a1",
    name: str = "test",
    fitness: float = 0.9,
    lineage: list[str] | None = None,
) -> ArchetypeRecord:
    return ArchetypeRecord(
        archetype_id=aid,
        name=name,
        version="1.0",
        pattern_data={"layers": [1, 2, 3]},
        source_experience="exp-001",
        fitness_score=fitness,
        created_at=time.time(),
        lineage=lineage or [],
    )


class TestPersistAndRetrieve:
    def test_persist_and_get(self, tmp_path: object) -> None:
        db = str(tmp_path) + "/test.db"  # type: ignore[operator]
        p = RetroDNAPersister(db)
        rec = _make_record()
        assert p.persist_archetype(rec) is True
        got = p.get_archetype("a1")
        assert got is not None
        assert got.name == "test"
        assert got.pattern_data == {"layers": [1, 2, 3]}

    def test_get_nonexistent(self) -> None:
        p = RetroDNAPersister()
        assert p.get_archetype("ghost") is None

    def test_duplicate_persist_returns_false(self) -> None:
        p = RetroDNAPersister()
        rec = _make_record()
        assert p.persist_archetype(rec) is True
        assert p.persist_archetype(rec) is False

    def test_count(self) -> None:
        p = RetroDNAPersister()
        assert p.count() == 0
        p.persist_archetype(_make_record("a1"))
        p.persist_archetype(_make_record("a2"))
        assert p.count() == 2


class TestListAndFilter:
    def test_list_all(self) -> None:
        p = RetroDNAPersister()
        p.persist_archetype(_make_record("a1", fitness=0.5))
        p.persist_archetype(_make_record("a2", fitness=0.9))
        all_recs = p.list_archetypes()
        assert len(all_recs) == 2

    def test_list_with_min_fitness(self) -> None:
        p = RetroDNAPersister()
        p.persist_archetype(_make_record("a1", fitness=0.3))
        p.persist_archetype(_make_record("a2", fitness=0.8))
        p.persist_archetype(_make_record("a3", fitness=0.95))
        filtered = p.list_archetypes(min_fitness=0.5)
        assert len(filtered) == 2
        assert all(r.fitness_score >= 0.5 for r in filtered)


class TestLineage:
    def test_lineage_tree_single(self) -> None:
        p = RetroDNAPersister()
        p.persist_archetype(_make_record("a1"))
        tree = p.get_lineage_tree("a1")
        assert len(tree) == 1

    def test_lineage_tree_multi_level(self) -> None:
        p = RetroDNAPersister()
        p.persist_archetype(_make_record("root", lineage=[]))
        p.persist_archetype(_make_record("child", lineage=["root"]))
        p.persist_archetype(_make_record("grandchild", lineage=["child"]))
        tree = p.get_lineage_tree("grandchild")
        ids = {r.archetype_id for r in tree}
        assert ids == {"grandchild", "child", "root"}

    def test_lineage_missing_parent(self) -> None:
        p = RetroDNAPersister()
        p.persist_archetype(_make_record("child", lineage=["missing-parent"]))
        tree = p.get_lineage_tree("child")
        assert len(tree) == 1


class TestPromoteAndFitness:
    def test_promote_to_genome(self) -> None:
        p = RetroDNAPersister()
        p.persist_archetype(_make_record("a1", fitness=0.95))
        genome = p.promote_to_genome("a1")
        assert genome["promoted"] is True
        assert genome["genome_id"] == "a1"

    def test_promote_nonexistent(self) -> None:
        p = RetroDNAPersister()
        assert p.promote_to_genome("ghost") == {}

    def test_fitness_ranking(self) -> None:
        p = RetroDNAPersister()
        for i in range(5):
            p.persist_archetype(_make_record(f"a{i}", fitness=i * 0.2))
        ranking = p.get_fitness_ranking(top_k=3)
        assert len(ranking) == 3
        assert ranking[0].fitness_score >= ranking[1].fitness_score

    def test_update_fitness(self) -> None:
        p = RetroDNAPersister()
        p.persist_archetype(_make_record("a1", fitness=0.5))
        assert p.update_fitness("a1", 0.99) is True
        got = p.get_archetype("a1")
        assert got is not None
        assert got.fitness_score == pytest.approx(0.99)

    def test_update_fitness_nonexistent(self) -> None:
        p = RetroDNAPersister()
        assert p.update_fitness("ghost", 0.5) is False


class TestPruning:
    def test_prune_low_fitness(self) -> None:
        p = RetroDNAPersister()
        p.persist_archetype(_make_record("low", fitness=0.1))
        p.persist_archetype(_make_record("high", fitness=0.9))
        removed = p.prune_low_fitness(0.5)
        assert removed == 1
        assert p.count() == 1
        assert p.get_archetype("high") is not None


class TestSQLitePersistence:
    def test_roundtrip_on_disk(self, tmp_path: object) -> None:
        db = os.path.join(str(tmp_path), "rt.db")
        p1 = RetroDNAPersister(db)
        p1.persist_archetype(_make_record("a1", fitness=0.88))
        del p1
        p2 = RetroDNAPersister(db)
        rec = p2.get_archetype("a1")
        assert rec is not None
        assert rec.fitness_score == pytest.approx(0.88)


class TestConcurrency:
    def test_concurrent_writes(self) -> None:
        p = RetroDNAPersister()
        errors: list[str] = []

        def write_batch(start: int) -> None:
            try:
                for i in range(start, start + 20):
                    p.persist_archetype(_make_record(f"a{i}", fitness=i * 0.01))
            except Exception as exc:  # noqa: BLE001
                errors.append(str(exc))

        threads = [threading.Thread(target=write_batch, args=(i * 20,)) for i in range(5)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        assert not errors
        assert p.count() == 100
