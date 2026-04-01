# ---
# domain: D-Execution
# layer: organ
# status: active
# ---
from __future__ import annotations

import logging
from collections.abc import Callable
from threading import RLock
from typing import Any

from nucleus.Z_Spore.interfaces.swarm import WorkerHandle, WorkerState


class WorkerHatchGatekeeper:
    """Validate hatch gates before placeholder registration starts."""

    def enforce_hatch_gates(
        self,
        *,
        spore_id: str,
        spore_config: dict[str, Any],
        workers: dict[str, WorkerHandle],
        lock: RLock,
        load_approval_router: Callable[[], Any],
        logger: logging.Logger,
    ) -> None:
        """Apply max-instance and approval gates using current swarm semantics."""
        max_instances = int(spore_config.get("max_instances", 99))
        with lock:
            current = sum(
                1
                for handle in workers.values()
                if handle.spore_id == spore_id
                and handle.state in (
                    WorkerState.HATCHING,
                    WorkerState.ACTIVE,
                    WorkerState.STARVING,
                )
            )
        if current >= max_instances:
            raise RuntimeError(
                f"[SwarmLifecycleManager] Max instances ({max_instances}) reached for "
                f"spore='{spore_id}'. Cannot hatch another worker."
            )

        if spore_config.get("requires_approval", False):
            try:
                approval_mod = load_approval_router()
                router = approval_mod.ApprovalRouter()
                result = router.request_approval(
                    task_id=spore_id,
                    plan=spore_config,
                    requester="SwarmLifecycleManager",
                )
                if not result.approved:
                    raise PermissionError(
                        f"[SwarmLifecycleManager] Worker hatch denied by ApprovalRouter: "
                        f"spore='{spore_id}' reason='{result.reason}'"
                    )
                logger.info(
                    "[SwarmLifecycleManager] Approval granted for spore='%s' req_id='%s'",
                    spore_id,
                    result.request_id,
                )
            except (ImportError, AttributeError) as exc:
                logger.debug("[SwarmLifecycleManager] ApprovalRouter unavailable, skipping: %s", exc)
