"""
---
Type: Module
Status: ACTIVE
Layer: L3
---
"""
from __future__ import annotations

import logging
import os
import sys

from nucleus.interfaces.swarm import WorkerBundle

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Genesis_Organ ≡ Omega_Calculator
# 内涵 ≝ {CompletionRate, EUEfficiency, AvgQuality, OmegaScore}
# 外延 ≝ {p | p ∈ D-Genesis ∧ scores(p, WorkerBundle)}
# 功能 ⊢ {ScoreBundle, MeetsThreshold, GeometricMean}
# =============================================================================

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Engineer'
Authority: organs/D-Genesis/AGENTS.md
Layer: L3
Constraint: "[!!] OMEGA_GEOMETRIC_MEAN"
Summary: 'Performance Scorer — Geometric weighted mean Ω score for WorkerBundle.
  Ω = C^0.35 · E^0.30 · Q^0.35.  CRYSTAL_THRESHOLD=0.72, FAST_TRACK=0.90,
  MIN_TASKS=5.  Returns 0.0 if minimum task count not met.'
Tags:
- performance
- scorer
- genesis
- omega
- crystallization
---
"""

_log = logging.getLogger(__name__)

# ── sys.path injection ────────────────────────────────────────────────────────
try:
    _project_root = os.environ.get("BOS_ROOT")
    if not _project_root:
        _current = os.path.dirname(os.path.abspath(__file__))
        while _current != "/":
            if os.path.exists(os.path.join(_current, "nucleus")) and os.path.exists(
                os.path.join(_current, "organs")
            ):
                _project_root = _current
                break
            _current = os.path.dirname(_current)
    if _project_root and _project_root not in sys.path:
        sys.path.insert(0, _project_root)
except OSError:
    pass

_log = logging.getLogger(__name__)


try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
except ImportError:
    BaseMembrane = object  # type: ignore[misc,assignment]


# ─────────────────────────────────────────────────────────────────────────────

# Ω score thresholds and constants
CRYSTAL_THRESHOLD: float = 0.72  # minimum Ω to be eligible for crystallization
FAST_TRACK_THRESHOLD: float = 0.90  # Ω threshold that bypasses the guard step
MIN_TASKS: int = 5  # minimum tasks required for a valid score
EU_BASELINE: float = 1000.0  # tasks per EU — efficiency normalisation denominator


class PerformanceScorer(BaseMembrane if BaseMembrane is not object else object):
    """Calculates the geometric weighted-mean Ω score for a WorkerBundle.

    Ω = C^0.35 · E^0.30 · Q^0.35

    Where:
        C = completion_rate = successful_tasks / total_tasks
        E = min(eu_efficiency / EU_BASELINE, 1.0)
            eu_efficiency = successful_tasks / max(total_eu_consumed, ε)
        Q = average quality score across all task results
    """

    # Exponent weights (must sum to 1.0)
    W_C: float = 0.35  # completion weight
    W_E: float = 0.30  # efficiency weight
    W_Q: float = 0.35  # quality weight

    def __init__(self) -> None:
        if BaseMembrane is not object:
            super().__init__(metadata_path="D-Genesis/organs/performance_scorer.py")  # type: ignore[call-arg]

    # ── Public API ────────────────────────────────────────────────────────────

    def score(self, bundle: WorkerBundle) -> float:
        """Compute the Ω score for a WorkerBundle.

        Args:
            bundle: Fully populated WorkerBundle after reap.

        Returns:
            Ω ∈ [0.0, 1.0].  Returns 0.0 if MIN_TASKS not met.
        """
        if bundle.total_tasks < MIN_TASKS:
            return 0.0

        C = self._completion_rate(bundle)
        E = self._eu_efficiency(bundle)
        Q = self._avg_quality(bundle)

        # Guard against zero in geometric mean
        if C <= 0.0 or E <= 0.0 or Q <= 0.0:
            return 0.0

        omega = (C**self.W_C) * (E**self.W_E) * (Q**self.W_Q)
        return max(0.0, min(1.0, omega))

    def meets_threshold(self, bundle: WorkerBundle) -> bool:
        """Return True if the bundle's Ω score ≥ CRYSTAL_THRESHOLD.

        Args:
            bundle: WorkerBundle to evaluate.

        Returns:
            True if eligible for crystallization consideration.
        """
        return self.score(bundle) >= CRYSTAL_THRESHOLD

    def is_fast_track(self, bundle: WorkerBundle) -> bool:
        """Return True if the bundle qualifies for fast-track crystallization (Ω ≥ 0.90).

        Fast-track proposals skip the ImmunityGuard permission check.
        """
        return self.score(bundle) >= FAST_TRACK_THRESHOLD

    # ── Factor calculations ───────────────────────────────────────────────────

    def _completion_rate(self, bundle: WorkerBundle) -> float:
        """C = successful_tasks / total_tasks, clamped to [0, 1]."""
        if bundle.total_tasks <= 0:
            return 0.0
        return min(1.0, bundle.successful_tasks / bundle.total_tasks)

    def _eu_efficiency(self, bundle: WorkerBundle) -> float:
        """E = min(eu_efficiency / EU_BASELINE, 1.0).

        eu_efficiency = successful_tasks per EU consumed.
        """
        eu = bundle.total_eu_consumed
        if eu <= 0.0:
            # No EU consumed — perfectly efficient (edge case)
            return 1.0
        efficiency_rate = bundle.successful_tasks / eu  # tasks per EU
        return min(efficiency_rate / EU_BASELINE, 1.0)

    def _avg_quality(self, bundle: WorkerBundle) -> float:
        """Q = average quality_score across task_results, or fall-back."""
        if not bundle.task_results:
            # No detailed results — use aggregate success signal
            return self._completion_rate(bundle)

        scores = [r.quality_score for r in bundle.task_results if r.quality_score > 0]
        if not scores:
            # No quality scores set — fall back to binary success average
            return sum(1.0 for r in bundle.task_results if r.success) / len(bundle.task_results)

        return sum(scores) / len(scores)

    def validate_internal_state(self) -> bool:  # type: ignore[override]
        return True


# Global singleton
Scorer = PerformanceScorer()
