from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Layer: L3
Owner: '@Engineer'
Summary: 'UtilityScorer — marginal utility scoring for tasks and workers in the B-OS economy.'
Tags:
- utility
- scorer
- economy
- nectar
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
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



import math

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane


class UtilityScorer(BaseMembrane):
    """Marginal utility scorer for tasks and workers.

    Provides three scoring primitives used by the dynamic Nectar market
    to reflect real-world task value, worker quality, and system load.
    """

    # ── Task scoring ──────────────────────────────────────────────────────────

    def score_task(
        self,
        domain: str,
        task_type: str,
        quality: float,
        latency_ms: float,
        eu_consumed: float,
    ) -> float:
        """Return marginal task utility in [0.0, 1.0].

        Formula::

            min(1.0, quality × (1 / (1 + latency_ms / 5000))
                           × (1 / max(1.0, eu_consumed / 100)))

        Args:
            domain:      Domain identifier (reserved for future per-domain tuning).
            task_type:   Task type string (reserved for future task-type tuning).
            quality:     Quality score in [0.0, 1.0].
            latency_ms:  Wall-clock latency in milliseconds (≥ 0).
            eu_consumed: Energy Units consumed by the task (≥ 0).

        Returns:
            Float in [0.0, 1.0].
        """
        latency_factor = 1.0 / (1.0 + latency_ms / 5000.0)
        eu_factor = 1.0 / max(1.0, eu_consumed / 100.0)
        return min(1.0, quality * latency_factor * eu_factor)

    # ── Worker scoring ────────────────────────────────────────────────────────

    def score_worker(
        self,
        success_rate: float,
        avg_quality: float,
        domain_coverage: int,
    ) -> float:
        """Return worker utility score in [0.0, 1.0].

        Formula::

            min(1.0, success_rate × avg_quality × (1 + log1p(domain_coverage) / 10))

        Args:
            success_rate:    Historical task success rate in [0.0, 1.0].
            avg_quality:     Average quality score in [0.0, 1.0].
            domain_coverage: Number of distinct domains the worker has served (≥ 0).

        Returns:
            Float in [0.0, 1.0].
        """
        breadth_bonus = 1.0 + math.log1p(domain_coverage) / 10.0
        return min(1.0, success_rate * avg_quality * breadth_bonus)

    # ── System-load adjustment ────────────────────────────────────────────────

    def marginal_system_utility(
        self,
        current_load: float,
        task_value: float,
    ) -> float:
        """Return load-adjusted task value, capped at task_value × 1.5.

        Tasks accepted under low system load are more valuable (counter-cyclical
        incentive to smooth utilization).

        Formula::

            task_value × (1.0 + 0.5 × (1.0 - current_load))   capped at task_value × 1.5

        Args:
            current_load: Current system load in [0.0, 1.0].
            task_value:   Base task value (any non-negative float).

        Returns:
            Adjusted task value ≥ task_value (or 0.0 if task_value == 0.0).
        """
        adjusted = task_value * (1.0 + 0.5 * (1.0 - current_load))
        return min(adjusted, task_value * 1.5)
