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
# Fitness Evaluator ≡ Module
# 内涵 ≝ {Fitness, Evaluator}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, FitnessEvaluator)}
# 功能 ⊢ {Fitness_Evaluator, Init_Fitness, Validate_Evaluator}
# =============================================================================

# ---
# domain: Z-Genesis
# layer: genesis
# status: active
# ---

from dataclasses import dataclass, field
from enum import Enum


class FitnessGrade(Enum):
    EXCELLENT = "excellent"  # >= 0.9
    GOOD = "good"  # >= 0.7
    FAIR = "fair"  # >= 0.5
    POOR = "poor"  # >= 0.3
    CRITICAL = "critical"  # < 0.3


@dataclass
class FitnessMetric:
    name: str
    value: float  # 0.0 – 1.0
    weight: float = 1.0
    threshold: float = 0.7


@dataclass
class FitnessReport:
    metrics: list[FitnessMetric]
    overall_score: float = 0.0
    grade: FitnessGrade = FitnessGrade.FAIR
    below_threshold: list[str] = field(default_factory=list)


class FitnessEvaluator:
    """Evaluates system fitness across multiple dimensions."""

    def __init__(self) -> None:
        self._metrics: dict[str, FitnessMetric] = {}

    def register_metric(
        self, name: str, weight: float = 1.0, threshold: float = 0.7
    ) -> None:
        self._metrics[name] = FitnessMetric(
            name=name, value=0.0, weight=weight, threshold=threshold
        )

    def update_metric(self, name: str, value: float) -> None:
        if name not in self._metrics:
            self.register_metric(name)
        self._metrics[name].value = max(0.0, min(1.0, value))

    def evaluate(self) -> FitnessReport:
        metrics = list(self._metrics.values())
        if not metrics:
            return FitnessReport(
                metrics=[], overall_score=0.0, grade=FitnessGrade.CRITICAL
            )

        total_weight = sum(m.weight for m in metrics)
        if total_weight == 0:
            return FitnessReport(
                metrics=metrics, overall_score=0.0, grade=FitnessGrade.CRITICAL
            )

        overall = sum(m.value * m.weight for m in metrics) / total_weight
        below = [m.name for m in metrics if m.value < m.threshold]

        grade = self._score_to_grade(overall)

        return FitnessReport(
            metrics=metrics,
            overall_score=overall,
            grade=grade,
            below_threshold=below,
        )

    def should_evolve(self, threshold: float = 0.7) -> bool:
        report = self.evaluate()
        return report.overall_score < threshold or len(report.below_threshold) > 0

    @staticmethod
    def _score_to_grade(score: float) -> FitnessGrade:
        if score >= 0.9:
            return FitnessGrade.EXCELLENT
        if score >= 0.7:
            return FitnessGrade.GOOD
        if score >= 0.5:
            return FitnessGrade.FAIR
        if score >= 0.3:
            return FitnessGrade.POOR
        return FitnessGrade.CRITICAL
