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
# Learning Evolution Bridge ≡ Module
# 内涵 ≝ {Learning, Evolution, Bridge}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, LearningEvolutionBridge)}
# 功能 ⊢ {Learning_Evolution, Evolution_Bridge, Bridge_Init}
# =============================================================================

# ---
# domain: D-Genesis
# layer: organ
# status: active
# ---

import importlib
import logging
import time
from collections import deque
from dataclasses import dataclass
from typing import Any

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

logger = logging.getLogger(__name__)


def _event_bus_mod() -> object | None:
    """Lazy-load the EventBus module to avoid cross-organ import at module level."""
    try:
        return importlib.import_module("organs.D_Execution.organs.engine.event_bus")
    except (ImportError, ModuleNotFoundError, AttributeError, OSError) as exc:
        logger.debug("LearningEvolutionBridge EventBus unavailable: %s", exc)
        return None


@dataclass
class _SuccessRecord:
    """Timestamped record of a successful agent completion."""

    timestamp: float
    event: Any  # BOSEvent at runtime


class LearningEvolutionBridge(BaseMembrane):
    """Monitors EventBus for agent_completed events and triggers genome
    solidification when a learning threshold is exceeded within a time window.

    Closes the retrotranscription loop: execution → learning → genome.
    """

    def __init__(
        self,
        success_threshold: int = 10,
        window_seconds: float = 3600.0,
    ) -> None:
        super().__init__(metadata_path="organs/D-Genesis/organs/learning_evolution_bridge.py")
        self._success_threshold = success_threshold
        self._window_seconds = window_seconds
        self._successes: deque[_SuccessRecord] = deque()
        self._listener_id = ""
        self._closed = False
        self._disabled = False

        bus_mod = _event_bus_mod()
        if bus_mod is None:
            self._disabled = True
            logger.warning("LearningEvolutionBridge initialised without EventBus; bridge disabled")
            return

        try:
            bus = bus_mod.EventBus.get_instance()
            self._listener_id = bus.add_listener()
        except (AttributeError, OSError, RuntimeError, TypeError, ValueError):
            self._disabled = True
            logger.exception("LearningEvolutionBridge failed to register EventBus listener")
            return

        logger.info(
            "LearningEvolutionBridge initialised — threshold=%d, window=%.0fs, listener=%s",
            success_threshold,
            window_seconds,
            self._listener_id,
        )

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def poll_and_evaluate(self) -> list[dict]:
        """Poll EventBus, track successes, and trigger evolution if threshold met.

        Returns a list of archetype solidification results (may be empty).
        """
        if self._disabled:
            return []

        bus_mod = _event_bus_mod()
        if bus_mod is None:
            logger.debug("LearningEvolutionBridge poll skipped: EventBus unavailable")
            return []

        try:
            bus = bus_mod.EventBus.get_instance()
            raw_events: list[Any] = bus.get_events(self._listener_id, max_count=50)
        except (AttributeError, OSError, RuntimeError, TypeError, ValueError):
            logger.exception("LearningEvolutionBridge failed to poll EventBus")
            return []

        successful_events: list[Any] = [
            ev
            for ev in raw_events
            if ev.event_type == "agent_completed" and ev.payload.get("success")
        ]

        now = time.time()
        for ev in successful_events:
            self._successes.append(_SuccessRecord(timestamp=now, event=ev))

        self._prune_window(now)

        results: list[dict] = []
        if self.check_learning_threshold(successful_events):
            window_events = [rec.event for rec in self._successes]
            result = self._trigger_evolution(window_events)
            results.append(result)

        return results

    def check_learning_threshold(self, events: list[Any]) -> bool:
        """Return True if accumulated successes in the window meet the threshold."""
        self._prune_window(time.time())
        return len(self._successes) >= self._success_threshold

    def close(self) -> None:
        """Remove the EventBus listener and release resources."""
        if getattr(self, "_closed", True):
            return
        if self._disabled or not self._listener_id:
            self._closed = True
            return

        bus_mod = _event_bus_mod()
        if bus_mod is None:
            logger.debug("Listener %s already removed or bus unavailable", self._listener_id)
            self._closed = True
            return
        try:
            bus_mod.EventBus.get_instance().remove_listener(self._listener_id)
            logger.info("Listener %s removed", self._listener_id)
        except (AttributeError, OSError, RuntimeError, TypeError, ValueError):
            logger.debug("Listener %s already removed or bus unavailable", self._listener_id)
        self._closed = True

    def __del__(self) -> None:
        if not hasattr(self, "_closed"):
            return
        try:
            self.close()
        except (AttributeError, OSError, RuntimeError, TypeError, ValueError):
            logger.debug("LearningEvolutionBridge cleanup failed", exc_info=True)

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------

    def _trigger_evolution(self, events: list[Any]) -> dict:
        """Build a review report from accumulated events and solidify knowledge."""
        review_report = self._build_review_report(events)
        logger.info(
            "Learning threshold reached (%d successes) — triggering solidification",
            len(self._successes),
        )

        try:
            from organs.D_Genesis.organs.autonomous_evolver import AutonomousEvolver

            evolver = AutonomousEvolver()
            result: dict = evolver.solidify_knowledge_to_archetype(review_report)
        except (AttributeError, ImportError, OSError, RuntimeError, TypeError, ValueError):
            logger.exception("Failed to solidify knowledge to archetype")
            result = {"status": "error", "message": "AutonomousEvolver unavailable or failed"}

        if result.get("status") == "solidified":
            self._publish_solidification_event(result)

        self._successes.clear()
        return result

    def _build_review_report(self, events: list[Any]) -> dict:
        """Aggregate successful events into a review report for the evolver."""
        scores: list[float] = []
        sources: set[str] = set()
        for ev in events:
            score = ev.payload.get("score")
            if isinstance(score, (int, float)):
                scores.append(float(score))
            sources.add(ev.source)

        avg_score = sum(scores) / len(scores) if scores else 0.0

        return {
            "vision_id": f"learning-bridge-{int(time.time())}",
            "metrics": {
                "holographic_score": avg_score,
                "success_count": len(events),
                "unique_sources": len(sources),
            },
        }

    def _publish_solidification_event(self, result: dict) -> None:
        """Publish an archetype_solidified event back to the EventBus."""
        eb_mod = _event_bus_mod()
        if eb_mod is None:
            logger.debug("Skipping archetype_solidified event: EventBus unavailable")
            return
        event = eb_mod.BOSEvent(
            event_type="archetype_solidified",
            source="LearningEvolutionBridge",
            payload={
                "archetype_id": result.get("archetype_id", ""),
                "path": result.get("path", ""),
            },
            timestamp=time.time(),
            event_id="",  # EventBus assigns one if empty
        )
        try:
            eb_mod.EventBus.get_instance().publish(event)
            logger.info("Published archetype_solidified event: %s", result.get("archetype_id"))
        except (AttributeError, OSError, RuntimeError, TypeError, ValueError):
            logger.exception("Failed to publish archetype_solidified event")

    def _prune_window(self, now: float) -> None:
        """Remove success records outside the time window."""
        cutoff = now - self._window_seconds
        while self._successes and self._successes[0].timestamp < cutoff:
            self._successes.popleft()
