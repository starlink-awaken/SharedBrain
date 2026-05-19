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
# Evolution Engine Impl ≡ Engine
# 内涵 ≝ {Evolution, Engine, Impl}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, EvolutionEngineImpl)}
# 功能 ⊢ {Evolution_Engine, Engine_Impl, Impl_Init}
# =============================================================================

# ---
# domain: Z-Genesis
# layer: genesis
# status: active
# ---

import logging
import time
import uuid
from typing import Any

from nucleus.Z_Genesis.interfaces.evolution_engine import (
    EvolutionReport,
    IEvolutionEngine,
    Improvement,
    Outcome,
)

logger = logging.getLogger(__name__)


class EvolutionEngine(IEvolutionEngine):
    """Concrete evolution engine that tracks outcomes and proposes improvements.

    Observes action outcomes, analyses success/failure patterns, and proposes
    targeted improvements for actions whose success rate falls below a
    configurable threshold.
    """

    DEFAULT_SUCCESS_THRESHOLD = 0.8

    def __init__(self, config: dict[str, Any] | None = None) -> None:
        self._config = config or {}
        self._outcomes: list[Outcome] = []
        self._improvements: list[Improvement] = []
        self._applied: list[Improvement] = []
        self._cycle_id: str = uuid.uuid4().hex[:12]
        self._success_threshold: float = self._config.get(
            "success_threshold", self.DEFAULT_SUCCESS_THRESHOLD
        )

    # -- IEvolutionEngine ----------------------------------------------------

    async def observe(self, outcome: Outcome) -> None:
        """Record an action outcome for analysis."""
        self._outcomes.append(outcome)
        logger.info("Observed outcome: %s", outcome.action)

    async def analyze(self) -> list[Improvement]:
        """Analyze outcomes and propose improvements for underperforming actions."""
        success_rate: dict[str, dict[str, int]] = {}
        for o in self._outcomes:
            bucket = success_rate.setdefault(o.action, {"success": 0, "total": 0})
            bucket["total"] += 1
            if self._is_success(o):
                bucket["success"] += 1

        improvements: list[Improvement] = []
        for action, stats in success_rate.items():
            rate = stats["success"] / max(stats["total"], 1)
            if rate < self._success_threshold:
                imp = Improvement(
                    description=(
                        f"Success rate {rate:.0%} below threshold "
                        f"for '{action}'"
                    ),
                    target_path=action,
                    change_type="refactor",
                    confidence=1.0 - rate,
                    evidence=[
                        f"total={stats['total']}",
                        f"success={stats['success']}",
                    ],
                )
                improvements.append(imp)

        improvements.sort(key=lambda i: i.confidence, reverse=True)
        self._improvements.extend(improvements)
        return improvements

    async def apply(self, improvement: Improvement) -> bool:
        """Apply an improvement (record acceptance; actual changes are delegated)."""
        self._applied.append(improvement)
        logger.info(
            "Applied improvement for target %s (confidence=%.2f)",
            improvement.target_path,
            improvement.confidence,
        )
        return True

    async def report(self) -> EvolutionReport:
        """Generate evolution cycle report."""
        return EvolutionReport(
            cycle_id=self._cycle_id,
            outcomes_analyzed=len(self._outcomes),
            improvements_proposed=len(self._improvements),
            improvements_accepted=len(self._applied),
            timestamp=time.time(),
        )

    # -- Extended helpers -----------------------------------------------------

    def get_cycle_id(self) -> str:
        return self._cycle_id

    def reset_cycle(self) -> str:
        """Start a new evolution cycle, preserving history."""
        self._cycle_id = uuid.uuid4().hex[:12]
        self._outcomes.clear()
        self._improvements.clear()
        return self._cycle_id

    @staticmethod
    def _is_success(outcome: Outcome) -> bool:
        """Determine success from *context* dict or *result* truthiness."""
        if "success" in outcome.context:
            return bool(outcome.context["success"])
        return bool(outcome.result)
