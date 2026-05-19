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
# Worker Hatch Finalizer ≡ Worker
# 内涵 ≝ {Worker, Hatch, Finalizer}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, WorkerHatchFinalizer)}
# 功能 ⊢ {Worker_Hatch, Hatch_Finalizer, Finalizer_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: organ
# status: active
# ---

import logging
import sqlite3
from collections.abc import Callable
from threading import RLock
from typing import Any

from nucleus.Z_Spore.interfaces.swarm import WorkerHandle


class WorkerHatchFinalizer:
    """Finalize post-hatch registration and best-effort side effects."""

    def finalize_hatch(
        self,
        *,
        placeholder_id: str,
        handle: WorkerHandle,
        spore_id: str,
        handler_type: str | None,
        workers: dict[str, WorkerHandle],
        thread_worker_ids: set[str],
        lock: RLock,
        persist_worker: Callable[[WorkerHandle], None] | None,
        ensure_watchdog: Callable[[], None],
        watch_worker: Callable[[WorkerHandle], None] | None,
        emit_lifecycle_event: Callable[[str, dict[str, Any]], None],
        store_agent_metadata: Callable[[str, str, int], None],
        logger: logging.Logger,
    ) -> WorkerHandle:
        """Replace the hatch placeholder and run best-effort spawn hooks."""
        with lock:
            workers.pop(placeholder_id, None)
            workers[handle.worker_id] = handle
            if handler_type == "internal_thread":
                thread_worker_ids.add(handle.worker_id)

        if persist_worker is not None:
            try:
                persist_worker(handle)
            except (AttributeError, OSError, RuntimeError, TypeError, ValueError, sqlite3.Error):
                logger.debug("[SwarmLifecycleManager] State store save_worker failed")

        ensure_watchdog()
        if watch_worker is not None:
            try:
                watch_worker(handle)
            except (TypeError, ValueError, AttributeError) as exc:
                logger.warning(
                    f"[SwarmLifecycleManager] Watchdog.watch failed for '{handle.worker_id}': {exc}"
                )

        logger.info(
            f"[SwarmLifecycleManager] ✅ Spawned worker='{handle.worker_id}' "
            f"spore='{spore_id}' pid={handle.pid}"
        )
        emit_lifecycle_event(
            "worker.spawned",
            {"worker_id": handle.worker_id, "spore_id": spore_id, "pid": handle.pid},
        )
        store_agent_metadata(handle.worker_id, spore_id, handle.pid)
        return handle
