"""
---
Type: Organ
Layer: L3
Domain: D-Genesis
Status: ACTIVE
Summary: Autonomous evolution scheduler — triggers learning and archetype crystallization automatically
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# EvolutionScheduler ≡ Scheduler
# 内涵 ≝ {Evolution, Scheduler, Autonomous}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, EvolutionScheduler)}
# 功能 ⊢ {Schedule_Evolution, Trigger_Training, Distill_Archetypes}
# =============================================================================
import logging
import threading
import time
from dataclasses import dataclass
from typing import Any

try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
except ImportError:
    BaseMembrane = object  # type: ignore[misc,assignment]

logger = logging.getLogger(__name__)


@dataclass
class EvolutionTrigger:
    """Trigger condition for evolution."""

    name: str
    min_experiences: int = 50
    min_interval_seconds: float = 3600.0  # 1 hour default
    last_triggered: float = 0.0
    trigger_count: int = 0


class EvolutionScheduler(BaseMembrane):
    """
    Autonomous evolution scheduler for D-Genesis.

    Monitors experience accumulation and triggers:
    1. RL training when experience buffer reaches threshold
    2. Archetype distillation when training converges
    3. Meta-learning adaptation on task completion

    Biological analogy: The "circadian rhythm" of the organism —
    periodic consolidation of learned patterns into DNA (archetypes).
    """

    def __init__(
        self,
        learning_orchestrator=None,
        check_interval_seconds: float = 300.0,  # check every 5 minutes
        auto_start: bool = False,
    ) -> None:
        if BaseMembrane is not object:
            super().__init__(metadata_path="organs/D-Genesis/organs/evolution_scheduler.py")
        self._orchestrator = learning_orchestrator
        self._check_interval = check_interval_seconds
        self._running = False
        self._thread: threading.Thread | None = None
        self._triggers: list[EvolutionTrigger] = [
            EvolutionTrigger("rl_training", min_experiences=20, min_interval_seconds=1800),
            EvolutionTrigger(
                "archetype_distillation", min_experiences=100, min_interval_seconds=7200
            ),
            EvolutionTrigger("spore_distillation", min_experiences=10, min_interval_seconds=3600),
        ]
        self._stats = {
            "checks": 0,
            "trainings": 0,
            "distillations": 0,
            "spore_distillations": 0,
            "errors": 0,
        }
        if auto_start:
            self.start()

    @property
    def domain(self) -> str:
        """Return the B-OS domain this scheduler belongs to."""
        return "D-Genesis"

    def start(self) -> None:
        """Start the background evolution scheduler thread."""
        if self._running:
            return
        self._running = True
        self._thread = threading.Thread(
            target=self._scheduler_loop,
            daemon=True,
            name="EvolutionScheduler",
        )
        self._thread.start()
        logger.info("[EvolutionScheduler] Started — check interval: %ss", self._check_interval)

    def stop(self) -> None:
        """Stop the evolution scheduler."""
        self._running = False
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=5.0)
        logger.info("[EvolutionScheduler] Stopped — stats: %s", self._stats)

    def _scheduler_loop(self) -> None:
        """Main scheduler loop — runs in background thread."""
        while self._running:
            try:
                self._check_and_trigger()
                self._stats["checks"] += 1
            except (KeyError, AttributeError) as exc:
                logger.error("[EvolutionScheduler] Error in check: %s", exc)
                self._stats["errors"] += 1
            time.sleep(self._check_interval)

    def _check_and_trigger(self) -> None:
        """Check all triggers and fire if conditions met."""
        if self._orchestrator is None:
            return
        now = time.time()

        # Check RL training trigger
        rl_trigger = self._triggers[0]
        exp_count = self._get_experience_count()
        if (
            exp_count >= rl_trigger.min_experiences
            and now - rl_trigger.last_triggered >= rl_trigger.min_interval_seconds
        ):
            self._fire_rl_training(rl_trigger, now)

        # Check archetype distillation trigger
        arch_trigger = self._triggers[1]
        if (
            exp_count >= arch_trigger.min_experiences
            and now - arch_trigger.last_triggered >= arch_trigger.min_interval_seconds
        ):
            self._fire_archetype_distillation(arch_trigger, now)

        # Check spore distillation trigger (Reverse Transcription)
        spore_trigger = self._triggers[2]
        if (
            exp_count >= spore_trigger.min_experiences
            and now - spore_trigger.last_triggered >= spore_trigger.min_interval_seconds
        ):
            self._fire_spore_distillation(spore_trigger, now)

    def _get_experience_count(self) -> int:
        """Get current experience buffer size."""
        try:
            if hasattr(self._orchestrator, "rl_engine"):
                rl = self._orchestrator.rl_engine
                if hasattr(rl, "_experience_buffer"):
                    return len(rl._experience_buffer)
                if hasattr(rl, "experience_count"):
                    return rl.experience_count
        except (AttributeError, TypeError):
            pass
        return 0

    def _fire_rl_training(self, trigger: EvolutionTrigger, now: float) -> None:
        """Trigger RL training cycle."""
        try:
            if hasattr(self._orchestrator, "run_learning_task"):
                self._orchestrator.run_learning_task("scheduled_rl")
            trigger.last_triggered = now
            trigger.trigger_count += 1
            self._stats["trainings"] += 1
            logger.info("[EvolutionScheduler] RL training triggered (#%d)", trigger.trigger_count)
        except (KeyError, AttributeError) as exc:
            logger.warning("[EvolutionScheduler] RL training failed: %s", exc)

    def _fire_archetype_distillation(self, trigger: EvolutionTrigger, now: float) -> None:
        """Trigger archetype distillation."""
        try:
            if hasattr(self._orchestrator, "distill_archetypes"):
                self._orchestrator.distill_archetypes()
            trigger.last_triggered = now
            trigger.trigger_count += 1
            self._stats["distillations"] += 1
            logger.info(
                "[EvolutionScheduler] Archetype distillation triggered (#%d)",
                trigger.trigger_count,
            )
        except (KeyError, AttributeError) as exc:
            logger.warning("[EvolutionScheduler] Archetype distillation failed: %s", exc)

    def _fire_spore_distillation(self, trigger: EvolutionTrigger, now: float) -> None:
        """Trigger spore distillation (Reverse Transcription)."""
        try:
            # We fire this via BOS-URI to trigger the metabolic check and governance
            # Fire and forget
            import asyncio

            from nucleus.Z_Microkernel.mesh.routing.uri_router import Router

            try:
                loop = asyncio.get_running_loop()
                loop.create_task(Router.call_async("bos://genesis/spore/distill"))
            except RuntimeError:
                # No running event loop — fire-and-forget not possible in sync context
                logger.debug("No running event loop; spore distillation deferred")

            trigger.last_triggered = now
            trigger.trigger_count += 1
            self._stats["spore_distillations"] += 1
            logger.info(
                "[EvolutionScheduler] Spore distillation (Reverse Transcription) triggered (#%d)",
                trigger.trigger_count,
            )
        except (KeyError, AttributeError, ImportError) as exc:
            logger.warning("[EvolutionScheduler] Spore distillation failed: %s", exc)

    def notify_experience(self, experience_count: int) -> None:
        """
        Notify scheduler that new experiences were added.
        Allows event-driven triggering in addition to time-based.
        """
        for trigger in self._triggers:
            if experience_count >= trigger.min_experiences:
                now = time.time()
                if now - trigger.last_triggered >= trigger.min_interval_seconds / 4:
                    logger.debug(
                        "[EvolutionScheduler] Experience threshold reached, scheduling check"
                    )
                    # Fire asynchronously
                    threading.Thread(target=self._check_and_trigger, daemon=True).start()
                    break

    def get_status(self) -> dict[str, Any]:
        """Return scheduler status for observability."""
        return {
            "running": self._running,
            "check_interval_s": self._check_interval,
            "stats": dict(self._stats),
            "triggers": [
                {
                    "name": t.name,
                    "trigger_count": t.trigger_count,
                    "last_triggered": t.last_triggered,
                }
                for t in self._triggers
            ],
        }

    @property
    def is_running(self) -> bool:
        return self._running

    def health_check(self) -> dict[str, Any]:
        """Return operational health metrics for this organ."""
        return {
            "organ": "EvolutionScheduler",
            "status": "running" if self._running else "stopped",
            "domain": self.domain,
            "stats": dict(self._stats),
        }
