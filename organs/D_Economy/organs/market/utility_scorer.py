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
# Utility Scorer ≡ Module
# 内涵 ≝ {Utility, Scorer}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, UtilityScorer)}
# 功能 ⊢ {Utility_Scorer, Init_Utility, Validate_Scorer}
# =============================================================================

# ---
# domain: D-Economy
# layer: organ
# status: active
# ---

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

"""UtilityScorer — weighted task scoring [0, 1] with online calibration."""


_DEFAULT_WEIGHTS: dict[str, float] = {
    "priority": 0.5,
    "complexity": 0.3,
    "urgency": 0.2,
}


class UtilityScorer(BaseMembrane):
    """Score tasks on a [0.0, 1.0] utility scale.

    Default weight formula::

        raw = (priority/10 * w_priority
               + complexity * w_complexity
               + urgency * w_urgency)
              / sum(weights)
        score = clamp(raw, 0.0, 1.0)

    The scorer can be calibrated from historical scores to shift internal
    weights toward better coverage of the empirical score distribution.

    Attributes:
        weights: Current scoring weights keyed by dimension name.
    """

    def __init__(self, weights: dict[str, float] | None = None) -> None:
        super().__init__()
        if weights is not None:
            self.weights = dict(weights)
        else:
            self.weights = dict(_DEFAULT_WEIGHTS)

    # ── Single-task scoring ───────────────────────────────────────────────────

    def score_task(self, task: dict) -> float:  # noqa: ANN001
        """Return a utility score in [0.0, 1.0] for a single task.

        Args:
            task: Dict with keys:
                  - ``priority``   (int/float, 1–10)
                  - ``complexity`` (float, 0–1)
                  - ``urgency``    (float, 0–1)
                  - ``domain``     (str, ignored in base scorer)

        Returns:
            Float in [0.0, 1.0].
        """
        priority: float = float(task.get("priority", 1))
        complexity: float = float(task.get("complexity", 0.0))
        urgency: float = float(task.get("urgency", 0.0))

        w_p = self.weights.get("priority", 0.0)
        w_c = self.weights.get("complexity", 0.0)
        w_u = self.weights.get("urgency", 0.0)

        weight_sum = w_p + w_c + w_u
        if weight_sum <= 0.0:
            return 0.0

        raw = (priority / 10.0 * w_p + complexity * w_c + urgency * w_u) / weight_sum
        return max(0.0, min(1.0, raw))

    # ── Batch scoring ─────────────────────────────────────────────────────────

    def score_batch(self, tasks: list[dict]) -> list[float]:
        """Score multiple tasks in one call.

        Args:
            tasks: List of task dicts (same schema as :meth:`score_task`).

        Returns:
            List of floats in [0.0, 1.0], same length as *tasks*.
        """
        return [self.score_task(t) for t in tasks]

    # ── Calibration ───────────────────────────────────────────────────────────

    def calibrate(self, historical_scores: list[float]) -> None:
        """Adjust internal weights based on historical score distribution.

        Strategy: compute the mean of historical scores and nudge all
        weights so the scorer's expected output better centres around the
        empirical mean.

        - If mean > 0.7 → reduce priority weight by 10% (deflate high scores)
        - If mean < 0.3 → increase priority weight by 10% (inflate low scores)
        - Otherwise     → weights remain unchanged

        After adjustment weights are re-normalised to sum to 1.0.

        Args:
            historical_scores: Non-empty list of past scores in [0.0, 1.0].
        """
        if not historical_scores:
            return

        mean = sum(historical_scores) / len(historical_scores)

        if mean > 0.7:
            self.weights["priority"] = self.weights.get("priority", 0.5) * 0.9
        elif mean < 0.3:
            self.weights["priority"] = self.weights.get("priority", 0.5) * 1.1

        # Re-normalise
        total = sum(self.weights.values())
        if total > 0.0:
            self.weights = {k: v / total for k, v in self.weights.items()}
