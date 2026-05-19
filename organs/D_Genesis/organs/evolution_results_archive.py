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
# Evolution Results Archive ≡ Module
# 内涵 ≝ {Evolution, Results, Archive}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, EvolutionResultsArchive)}
# 功能 ⊢ {Evolution_Results, Results_Archive, Archive_Init}
# =============================================================================

# ---
# domain: D-Genesis
# layer: organ
# status: active
# ---

import logging
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError:
    class BaseMembrane:
        metadata_path = ""
        def __init__(self) -> None: pass
        def get_status(self) -> dict[str, str]: return {"status": "active"}
        def health_check(self) -> bool: return True


@dataclass
class EvolutionResult:
    result_id: str
    generation: int
    fitness: float
    config: dict
    metrics: dict = field(default_factory=dict)
    timestamp: float = 0.0


class EvolutionResultsArchive(BaseMembrane):
    """Archive for storing and querying evolution results across generations."""

    def __init__(self) -> None:
        super().__init__()
        self._results: dict[str, EvolutionResult] = {}

    def store_result(self, result: EvolutionResult) -> None:
        self._results[result.result_id] = result
        logger.info("Stored result %s (gen %d, fitness %.4f)", result.result_id, result.generation, result.fitness)

    def get_result(self, result_id: str) -> EvolutionResult | None:
        return self._results.get(result_id)

    def get_generation(self, generation: int) -> list[EvolutionResult]:
        return [r for r in self._results.values() if r.generation == generation]

    def get_best(self, n: int = 1) -> list[EvolutionResult]:
        sorted_results = sorted(self._results.values(), key=lambda r: r.fitness, reverse=True)
        return sorted_results[:n]

    def get_fitness_trend(self) -> list[tuple[int, float]]:
        gen_best: dict[int, float] = {}
        for r in self._results.values():
            if r.generation not in gen_best or r.fitness > gen_best[r.generation]:
                gen_best[r.generation] = r.fitness
        return sorted(gen_best.items())

    def get_pareto_front(self, metrics: list[str]) -> list[EvolutionResult]:
        candidates = [r for r in self._results.values() if all(m in r.metrics for m in metrics)]
        if not candidates:
            return []
        front: list[EvolutionResult] = []
        for candidate in candidates:
            dominated = False
            for other in candidates:
                if other is candidate:
                    continue
                if all(other.metrics[m] >= candidate.metrics[m] for m in metrics) and any(
                    other.metrics[m] > candidate.metrics[m] for m in metrics
                ):
                    dominated = True
                    break
            if not dominated:
                front.append(candidate)
        return front

    def prune_below(self, fitness_threshold: float) -> int:
        to_remove = [rid for rid, r in self._results.items() if r.fitness < fitness_threshold]
        for rid in to_remove:
            del self._results[rid]
        logger.info("Pruned %d results below fitness %.4f", len(to_remove), fitness_threshold)
        return len(to_remove)

    def get_stats(self) -> dict:
        if not self._results:
            return {"total": 0, "generations": 0, "best_fitness": 0.0, "worst_fitness": 0.0, "avg_fitness": 0.0}
        all_fitness = [r.fitness for r in self._results.values()]
        generations = {r.generation for r in self._results.values()}
        return {
            "total": len(self._results),
            "generations": len(generations),
            "best_fitness": max(all_fitness),
            "worst_fitness": min(all_fitness),
            "avg_fitness": sum(all_fitness) / len(all_fitness),
        }
