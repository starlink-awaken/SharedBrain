from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Fitness Evaluator ≡ Module
# 内涵 ≝ {Fitness, Evaluator}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, FitnessEvaluator)}
# 功能 ⊢ {Fitness_Evaluator, Init_Fitness, Validate_Evaluator}
# =============================================================================

# ---
# domain: devtools
# layer: tooling
# status: active
# ---

import logging
from dataclasses import dataclass, field
from datetime import UTC, datetime

logger = logging.getLogger(__name__)


@dataclass
class FitnessScore:
    dimension: str
    score: float
    details: str


@dataclass
class FitnessReport:
    scores: list[FitnessScore]
    overall: float
    timestamp: str
    recommendations: list[str] = field(default_factory=list)


class ArchitectureFitnessEvaluator:
    """Standalone devtool for evaluating architecture fitness dimensions."""

    def __init__(self) -> None:
        pass

    def evaluate_coupling(self, module_graph: dict) -> FitnessScore:
        n_modules = len(module_graph)
        total_edges = sum(len(deps) for deps in module_graph.values())

        if n_modules > 1:
            coupling_ratio = total_edges / (n_modules * (n_modules - 1))
        else:
            coupling_ratio = 0.0

        score = max(0.0, min(10.0, 10 - coupling_ratio * 20))
        return FitnessScore(
            dimension="coupling",
            score=score,
            details=f"Coupling ratio: {coupling_ratio:.3f}, {total_edges} cross-module dependencies",
        )

    def evaluate_cohesion(self, module_graph: dict) -> FitnessScore:
        module_names = set(module_graph.keys())
        ratios: list[float] = []

        for _module, deps in module_graph.items():
            total_deps = len(deps)
            if total_deps == 0:
                ratios.append(1.0)
            else:
                internal_deps = sum(1 for d in deps if d in module_names)
                ratios.append(internal_deps / total_deps)

        avg_cohesion = sum(ratios) / len(ratios) if ratios else 1.0
        score = max(0.0, min(10.0, avg_cohesion * 10))
        return FitnessScore(
            dimension="cohesion",
            score=score,
            details=f"Average cohesion: {avg_cohesion:.3f}",
        )

    def evaluate_complexity(self, loc_per_module: dict) -> FitnessScore:
        if not loc_per_module:
            avg_loc = 0.0
        else:
            avg_loc = sum(loc_per_module.values()) / len(loc_per_module)

        if avg_loc <= 200:
            score = 10.0
        elif avg_loc <= 500:
            score = 7.0
        elif avg_loc <= 1000:
            score = 4.0
        else:
            score = 2.0

        return FitnessScore(
            dimension="complexity",
            score=score,
            details=f"Average LOC: {avg_loc:.0f}, {len(loc_per_module)} modules",
        )

    def evaluate_layering(self, layer_violations: int) -> FitnessScore:
        if layer_violations == 0:
            score = 10.0
        else:
            score = max(0.0, min(10.0, 10 - layer_violations * 2))

        return FitnessScore(
            dimension="layering",
            score=score,
            details=f"{layer_violations} layer violations detected",
        )

    def evaluate_all(
        self,
        module_graph: dict,
        loc_per_module: dict,
        layer_violations: int,
    ) -> FitnessReport:
        coupling = self.evaluate_coupling(module_graph)
        cohesion = self.evaluate_cohesion(module_graph)
        complexity = self.evaluate_complexity(loc_per_module)
        layering = self.evaluate_layering(layer_violations)

        scores = [coupling, cohesion, complexity, layering]
        overall = sum(s.score for s in scores) / len(scores)
        timestamp = datetime.now(UTC).isoformat()

        recommendations: list[str] = []
        if coupling.score < 7.0:
            recommendations.append(
                "Reduce cross-module dependencies to improve coupling"
            )
        if cohesion.score < 7.0:
            recommendations.append(
                "Increase internal cohesion within modules"
            )
        if complexity.score < 7.0:
            recommendations.append(
                "Break down large modules to reduce complexity"
            )
        if layering.score < 7.0:
            recommendations.append(
                "Fix layer violations to maintain architecture integrity"
            )

        return FitnessReport(
            scores=scores,
            overall=overall,
            timestamp=timestamp,
            recommendations=recommendations,
        )

    def compare_reports(self, old: FitnessReport, new: FitnessReport) -> dict:
        old_by_dim = {s.dimension: s.score for s in old.scores}
        new_by_dim = {s.dimension: s.score for s in new.scores}

        dimension_deltas: dict[str, float] = {}
        improved: list[str] = []
        degraded: list[str] = []

        all_dims = set(old_by_dim) | set(new_by_dim)
        for dim in sorted(all_dims):
            old_score = old_by_dim.get(dim, 0.0)
            new_score = new_by_dim.get(dim, 0.0)
            delta = new_score - old_score
            dimension_deltas[dim] = delta
            if delta > 0:
                improved.append(dim)
            elif delta < 0:
                degraded.append(dim)

        return {
            "overall_delta": new.overall - old.overall,
            "dimension_deltas": dimension_deltas,
            "improved": improved,
            "degraded": degraded,
        }
