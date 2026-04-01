"""
---
Type: Engine Submodule
Status: ACTIVE
Layer: L3
Summary: CallDispatcher — BaseMembrane.call() action handlers for SwarmLifecycleManager.
  Extracted from SwarmLifecycleManager._handle_spawn/reap/update_state/governance_action/list_active().
Version: 1.0.0
Authority: organs/D-Execution/AGENTS.md

Responsibility: Single — handle BaseMembrane.call() action dispatch.
This is infrastructure plumbing, not domain logic.
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from nucleus.Z_Spore.interfaces.swarm import WorkerState


_log = logging.getLogger(__name__)


class CallDispatcher:
    """
    Handles BaseMembrane.call() action dispatch for swarm lifecycle.

    Responsibility: Single — translate action strings + param dicts into
    SwarmLifecycleManager method calls and return serialisable result dicts.
    """

    def __init__(
        self,
        manager: Any,  # SwarmLifecycleManager instance
    ) -> None:
        self._manager = manager

    def dispatch(
        self,
        action: str,
        params: dict[str, Any] | None,
    ) -> dict[str, Any]:
        """Dispatch an action string to the appropriate handler method."""
        params = params or {}
        handler_name = f"_handle_{action}"
        handler = getattr(self, handler_name, None)
        if handler is not None:
            return handler(params)
        return {
            "status": "error",
            "message": f"Action '{action}' not implemented",
        }

    # ─── Action handlers ───────────────────────────────────────────────────────

    def _handle_spawn(self, params: dict[str, Any]) -> dict[str, Any]:
        capability = params.get("capability", "")
        eu_budget = float(params.get("eu_budget", 0))
        task_prompt = params.get("task_prompt", "")
        cost_class = params.get("cost_class")
        handle = self._manager.spawn(
            capability, eu_budget, task_prompt, cost_class=cost_class
        )
        return {
            "status": "ok",
            "worker_id": handle.worker_id,
            "pid": handle.pid,
            "state": handle.state.value,
        }

    def _handle_reap(self, params: dict[str, Any]) -> dict[str, Any]:
        worker_id = params.get("worker_id", "")
        reason = params.get("reason", "api_request")
        bundle = self._manager.reap_by_id(worker_id, reason=reason)
        return {
            "status": "ok",
            "worker_id": worker_id,
            "total_tasks": bundle.total_tasks,
            "successful_tasks": bundle.successful_tasks,
            "total_eu_consumed": bundle.total_eu_consumed,
        }

    def _handle_update_state(self, params: dict[str, Any]) -> dict[str, Any]:
        from nucleus.Z_Spore.interfaces.swarm import WorkerState

        worker_id = params.get("worker_id", "")
        new_state_str = params.get("new_state", "")
        try:
            new_state = WorkerState(new_state_str)
        except ValueError:
            return {"status": "error", "message": f"Unknown state: {new_state_str}"}
        self._manager.update_state(worker_id, new_state)
        return {"status": "ok", "worker_id": worker_id, "new_state": new_state_str}

    def _handle_governance_action(self, params: dict[str, Any]) -> dict[str, Any]:
        worker_id = params.get("worker_id", "")
        action = params.get("action", "")
        actor_id = params.get("actor_id", "")
        reason = params.get("reason", "")
        result = self._manager.apply_governance_action(
            worker_id,
            action=action,
            actor_id=actor_id,
            reason=reason,
        )
        return {"status": "ok", **result}

    def _handle_list_active(self, params: dict[str, Any]) -> dict[str, Any]:
        handles = self._manager.list_active()
        return {
            "status": "ok",
            "workers": [
                {
                    "worker_id": h.worker_id,
                    "spore_id": h.spore_id,
                    "state": h.state.value,
                    "pid": h.pid,
                    "eu_remaining": h.eu_remaining,
                }
                for h in handles
            ],
        }
