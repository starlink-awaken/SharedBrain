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
# Worker Hatch Attempt ≡ Worker
# 内涵 ≝ {Worker, Hatch, Attempt}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, WorkerHatchAttempt)}
# 功能 ⊢ {Worker_Hatch, Hatch_Attempt, Attempt_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: organ
# status: active
# ---

import logging
from collections.abc import Callable
from threading import RLock
from typing import Any

from nucleus.Z_Spore.interfaces.swarm import WorkerHandle, WorkerState


class WorkerHatchAttempt:
    """Run the placeholder-backed hatch attempt before post-hatch finalization."""

    def run_hatch(
        self,
        *,
        placeholder_id: str,
        spore_id: str,
        spore_config: dict[str, Any],
        task_prompt: str,
        eu_budget: float,
        soul_context: dict | None,
        workers: dict[str, WorkerHandle],
        lock: RLock,
        ensure_result_collector: Callable[[], None],
        ensure_watchdog: Callable[[], None],
        hatch_worker: Callable[[dict[str, Any], str, float, dict | None], WorkerHandle],
        logger: logging.Logger,
    ) -> WorkerHandle:
        """Register a placeholder, run hatch, and clean up on hatch failure."""
        placeholder = WorkerHandle(
            worker_id=placeholder_id,
            spore_id=spore_id,
            pid=-1,
            state=WorkerState.HATCHING,
            eu_budget=eu_budget,
        )
        with lock:
            workers[placeholder_id] = placeholder

        try:
            ensure_result_collector()
            ensure_watchdog()
            return hatch_worker(spore_config, task_prompt, eu_budget, soul_context)
        except (TypeError, ValueError, AttributeError) as exc:
            with lock:
                workers.pop(placeholder_id, None)
            logger.error(f"[SwarmLifecycleManager] Hatch failed for spore='{spore_id}': {exc}")
            raise
