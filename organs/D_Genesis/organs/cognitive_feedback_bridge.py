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
# Cognitive Feedback Bridge ≡ Module
# 内涵 ≝ {Cognitive, Feedback, Bridge}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, CognitiveFeedbackBridge)}
# 功能 ⊢ {Cognitive_Feedback, Feedback_Bridge, Bridge_Init}
# =============================================================================

# ---
# domain: D-Genesis
# layer: organ
# status: active
# ---

import importlib
import logging
import time
from dataclasses import dataclass, field
from typing import Any

_log = logging.getLogger(__name__)

__all__ = ["CognitiveFeedbackBridge", "FeedbackExperience"]

_TASK_ID = "cognitive_feedback"


@dataclass
class FeedbackExperience:
    """A single experience derived from cognitive loop output."""

    source: str
    action: str
    reward: float
    state: dict[str, Any]
    next_state: dict[str, Any]
    timestamp: float = field(default_factory=time.time)
    done: bool = True


class CognitiveFeedbackBridge:
    """Captures CognitiveLoop.THINK outputs and feeds them into the
    evolution pipeline via EvolutionScheduler.

    The bridge converts cognitive-loop artefacts (insights, decisions,
    confidence scores) into :class:`FeedbackExperience` records that the
    RL engine can learn from, then notifies the scheduler so
    threshold-based evolution triggers can fire.
    """

    def __init__(self) -> None:
        self._evolution_scheduler: Any | None = None
        self._experiences: list[FeedbackExperience] = []

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def process_think_result(self, think_output: dict[str, Any]) -> dict[str, Any]:
        """Process a THINK phase result into evolution experiences.

        Args:
            think_output: Dict typically containing keys such as
                ``recommended_mode``, ``thinking_steps``, ``problem_type``,
                ``analysis``, ``decisions``, ``insights``, ``confidence``.

        Returns:
            ``{"experiences_recorded": int, "evolution_triggered": bool}``
        """
        if not think_output:
            return {"experiences_recorded": 0, "evolution_triggered": False}

        experiences: list[FeedbackExperience] = []

        # 1. Insights list — each becomes an experience
        for insight in think_output.get("insights", []):
            text = insight if isinstance(insight, str) else str(insight)
            experiences.append(
                FeedbackExperience(
                    source="think_insight",
                    action=f"insight:{text[:80]}",
                    reward=think_output.get("confidence", 0.5),
                    state={"problem_type": think_output.get("problem_type", "unknown")},
                    next_state={"insight": text[:120]},
                )
            )

        # 2. Decisions list
        for decision in think_output.get("decisions", []):
            text = decision if isinstance(decision, str) else str(decision)
            experiences.append(
                FeedbackExperience(
                    source="think_decision",
                    action=f"decide:{text[:80]}",
                    reward=think_output.get("confidence", 0.6),
                    state={"problem_type": think_output.get("problem_type", "unknown")},
                    next_state={"decision": text[:120]},
                )
            )

        # 3. Recommended mode as a strategy experience
        mode = think_output.get("recommended_mode")
        if mode:
            experiences.append(
                FeedbackExperience(
                    source="think_strategy",
                    action=f"strategy:{mode}",
                    reward=think_output.get("confidence", 0.5),
                    state={"problem_type": think_output.get("problem_type", "unknown")},
                    next_state={"recommended_mode": mode},
                )
            )

        # 4. Analysis text (if present)
        analysis = think_output.get("analysis")
        if analysis:
            experiences.append(
                FeedbackExperience(
                    source="think_analysis",
                    action=f"analyze:{str(analysis)[:80]}",
                    reward=think_output.get("confidence", 0.5),
                    state={"problem_type": think_output.get("problem_type", "unknown")},
                    next_state={"analysis_summary": str(analysis)[:120]},
                )
            )

        recorded = self._record_experiences(experiences)
        triggered = self._maybe_notify_scheduler()

        return {"experiences_recorded": recorded, "evolution_triggered": triggered}

    def process_governance_decision(self, decision: dict[str, Any]) -> dict[str, Any]:
        """Feed a governance decision outcome into the learning pipeline.

        Args:
            decision: Dict with keys like ``decision_type``, ``outcome``,
                ``confidence``, ``reasoning``.

        Returns:
            ``{"experiences_recorded": int, "evolution_triggered": bool}``
        """
        if not decision:
            return {"experiences_recorded": 0, "evolution_triggered": False}

        decision_type = decision.get("decision_type", "unknown")
        confidence = decision.get("confidence", 0.5)
        outcome = decision.get("outcome", "")

        exp = FeedbackExperience(
            source="governance_decision",
            action=decision_type,
            reward=float(confidence),
            state={
                "decision_type": decision_type,
                "reasoning": str(decision.get("reasoning", ""))[:200],
            },
            next_state={
                "outcome": str(outcome)[:200],
            },
        )

        recorded = self._record_experiences([exp])
        triggered = self._maybe_notify_scheduler()

        return {"experiences_recorded": recorded, "evolution_triggered": triggered}

    @property
    def experience_count(self) -> int:
        """Total experiences recorded in this bridge instance."""
        return len(self._experiences)

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------

    def _record_experiences(self, experiences: list[FeedbackExperience]) -> int:
        """Persist experiences to the internal buffer and RL engine."""
        recorded = 0
        for exp in experiences:
            self._experiences.append(exp)
            try:
                scheduler = self._get_scheduler()
                if scheduler._orchestrator and hasattr(scheduler._orchestrator, "rl_engine"):
                    scheduler._orchestrator.rl_engine.add_experience(
                        task_id=_TASK_ID,
                        state=exp.state,
                        action=exp.action,
                        reward=exp.reward,
                        next_state=exp.next_state,
                        done=exp.done,
                    )
            except Exception:  # noqa: BLE001
                _log.debug("RL engine unavailable; experience buffered locally only")
            recorded += 1
        return recorded

    def _maybe_notify_scheduler(self) -> bool:
        """Notify the EvolutionScheduler if experience count is meaningful."""
        try:
            scheduler = self._get_scheduler()
            count = len(self._experiences)
            scheduler.notify_experience(count)
            return count >= scheduler._triggers[0].min_experiences
        except Exception:  # noqa: BLE001
            _log.debug("Scheduler notification skipped")
        return False

    def _get_scheduler(self) -> object:
        """Lazy-load EvolutionScheduler to avoid circular imports."""
        if self._evolution_scheduler is None:
            mod = importlib.import_module("organs.D_Genesis.organs.evolution_scheduler")
            self._evolution_scheduler = mod.EvolutionScheduler()
        return self._evolution_scheduler
