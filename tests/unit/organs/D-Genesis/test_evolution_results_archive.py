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
# Test Evolution Results Archive ≡ Test
# 内涵 ≝ {Test, Evolution, Results, Archive}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, TestEvolutionResultsArchive)}
# 功能 ⊢ {Test_Evolution, Evolution_Results, Results_Init}
# =============================================================================

# ---
# domain: D-Genesis
# layer: test
# status: active
# ---

import pytest

from organs.D_Genesis.organs.evolution_results_archive import (
    EvolutionResult,
    EvolutionResultsArchive,
)


@pytest.fixture
def archive() -> EvolutionResultsArchive:
    return EvolutionResultsArchive()


def _make_result(rid: str, gen: int, fitness: float, metrics: dict | None = None) -> EvolutionResult:
    return EvolutionResult(
        result_id=rid, generation=gen, fitness=fitness, config={"param": gen}, metrics=metrics or {}, timestamp=0.0
    )


def test_store_and_get(archive: EvolutionResultsArchive) -> None:
    r = _make_result("r1", 1, 0.9)
    archive.store_result(r)
    assert archive.get_result("r1") is r


def test_get_result_none(archive: EvolutionResultsArchive) -> None:
    assert archive.get_result("nonexistent") is None


def test_get_generation(archive: EvolutionResultsArchive) -> None:
    archive.store_result(_make_result("r1", 1, 0.8))
    archive.store_result(_make_result("r2", 1, 0.9))
    archive.store_result(_make_result("r3", 2, 0.7))
    assert len(archive.get_generation(1)) == 2
    assert len(archive.get_generation(2)) == 1


def test_get_best(archive: EvolutionResultsArchive) -> None:
    archive.store_result(_make_result("r1", 1, 0.5))
    archive.store_result(_make_result("r2", 1, 0.9))
    archive.store_result(_make_result("r3", 2, 0.7))
    best = archive.get_best(2)
    assert len(best) == 2
    assert best[0].fitness == 0.9
    assert best[1].fitness == 0.7


def test_get_fitness_trend(archive: EvolutionResultsArchive) -> None:
    archive.store_result(_make_result("r1", 1, 0.5))
    archive.store_result(_make_result("r2", 1, 0.6))
    archive.store_result(_make_result("r3", 2, 0.8))
    trend = archive.get_fitness_trend()
    assert trend == [(1, 0.6), (2, 0.8)]


def test_get_pareto_front(archive: EvolutionResultsArchive) -> None:
    archive.store_result(_make_result("r1", 1, 0.9, metrics={"speed": 10, "accuracy": 0.8}))
    archive.store_result(_make_result("r2", 1, 0.8, metrics={"speed": 8, "accuracy": 0.95}))
    archive.store_result(_make_result("r3", 1, 0.7, metrics={"speed": 7, "accuracy": 0.7}))
    front = archive.get_pareto_front(["speed", "accuracy"])
    ids = {r.result_id for r in front}
    assert "r1" in ids
    assert "r2" in ids
    assert "r3" not in ids


def test_get_pareto_front_empty(archive: EvolutionResultsArchive) -> None:
    assert archive.get_pareto_front(["speed"]) == []


def test_prune_below(archive: EvolutionResultsArchive) -> None:
    archive.store_result(_make_result("r1", 1, 0.3))
    archive.store_result(_make_result("r2", 1, 0.8))
    archive.store_result(_make_result("r3", 2, 0.5))
    removed = archive.prune_below(0.5)
    assert removed == 1
    assert archive.get_result("r1") is None
    assert archive.get_result("r2") is not None


def test_get_stats(archive: EvolutionResultsArchive) -> None:
    archive.store_result(_make_result("r1", 1, 0.5))
    archive.store_result(_make_result("r2", 1, 0.9))
    archive.store_result(_make_result("r3", 2, 0.7))
    stats = archive.get_stats()
    assert stats["total"] == 3
    assert stats["generations"] == 2
    assert stats["best_fitness"] == 0.9
    assert stats["worst_fitness"] == 0.5


def test_get_stats_empty(archive: EvolutionResultsArchive) -> None:
    stats = archive.get_stats()
    assert stats["total"] == 0
    assert stats["avg_fitness"] == 0.0


def test_get_best_single(archive: EvolutionResultsArchive) -> None:
    archive.store_result(_make_result("r1", 1, 0.95))
    best = archive.get_best(1)
    assert len(best) == 1
    assert best[0].result_id == "r1"
