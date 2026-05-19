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
# Worker Reap Orchestrator ≡ Worker
# 内涵 ≝ {Worker, Reap, Orchestrator}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, WorkerReapOrchestrator)}
# 功能 ⊢ {Worker_Reap, Reap_Orchestrator, Orchestrator_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: organ
# status: active
# ---

import logging
import sqlite3
from collections.abc import Callable
from typing import Any

from nucleus.Z_Spore.interfaces.swarm import WorkerBundle, WorkerState


class WorkerReapOrchestrator:
    """Coordinate reap teardown, bundle assembly, and post-reap bookkeeping."""

    def orchestrate_reap(
        self,
        *,
        worker_id: str,
        reason: str,
        unwatch_worker: Callable[[str], None] | None,
        terminate_worker: Callable[[str, str], None],
        unregister_synapse: Callable[[str], None],
        build_bundle: Callable[[str], WorkerBundle],
        ensure_reward_engines: Callable[[], None],
        get_nectar_engine: Callable[[], Any | None],
        get_crystal_gate: Callable[[], Any | None],
        transition_state: Callable[[str, WorkerState], None],
        mark_reaped: Callable[[str], None] | None,
        logger: logging.Logger,
        crystallizing_transition_errors: tuple[type[BaseException], ...] = (),
    ) -> WorkerBundle:
        """Run the reap pipeline while preserving SwarmLifecycleManager semantics."""
        if unwatch_worker is not None:
            try:
                unwatch_worker(worker_id)
            except (TypeError, ValueError, AttributeError) as exc:
                logger.debug(f"[SwarmLifecycleManager] Watchdog.unwatch skipped: {exc}")

        try:
            terminate_worker(worker_id, reason)
        except KeyError:
            logger.debug(
                f"[SwarmLifecycleManager] Hatcher doesn't own '{worker_id}' — may be internal_thread"
            )
        except (TypeError, ValueError, AttributeError) as exc:
            logger.warning(f"[SwarmLifecycleManager] Terminate error for '{worker_id}': {exc}")

        unregister_synapse(worker_id)
        bundle = build_bundle(worker_id)

        ensure_reward_engines()
        nectar_engine = get_nectar_engine()
        if nectar_engine is not None and bundle.task_results:
            try:
                total_nectar = 0.0
                for result in bundle.task_results:
                    task_budget = result.eu_consumed * 1.5
                    nectar = nectar_engine.calculate_reward(result, task_budget)
                    total_nectar += nectar
                if total_nectar > 0:
                    nectar_engine.distribute(worker_id, total_nectar)
                    bundle.nectar_earned = total_nectar
                    logger.info(
                        f"[SwarmLifecycleManager] 💰 Nectar {total_nectar:.1f} EU "
                        f"distributed to '{worker_id}'"
                    )
            except (TypeError, ValueError, AttributeError) as exc:
                logger.warning(f"[SwarmLifecycleManager] Nectar calculation skipped: {exc}")

        crystal_gate = get_crystal_gate()
        if crystal_gate is not None:
            try:
                transition_state(worker_id, WorkerState.CRYSTALLIZING)
            except crystallizing_transition_errors:
                pass

            try:
                proposal = crystal_gate.propose(bundle)
                if proposal.approved:
                    committed = crystal_gate.commit_with_bundle(proposal, bundle)
                    if committed:
                        logger.info(
                            f"[SwarmLifecycleManager] 💎 Worker '{worker_id}' "
                            f"crystallized (Ω={proposal.omega_score:.3f})"
                        )
            except (TypeError, ValueError, AttributeError) as exc:
                logger.warning(f"[SwarmLifecycleManager] Crystallization skipped: {exc}")

        transition_state(worker_id, WorkerState.REAPED)

        if mark_reaped is not None:
            try:
                mark_reaped(worker_id)
            except (AttributeError, OSError, RuntimeError, TypeError, ValueError, sqlite3.Error):
                logger.debug("[SwarmLifecycleManager] State store mark_reaped failed")

        return bundle
