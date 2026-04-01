"""
---
Type: Engine Submodule
Status: ACTIVE
Layer: L3
Summary: SwarmGovernance — runtime governance action application for swarm workers.
  Extracted from SwarmLifecycleManager.apply_governance_action() and helpers.
Version: 1.0.0
Authority: organs/D-Execution/AGENTS.md

Responsibility: Single — apply runtime governance actions (DOWNGRADE/RESTORE/FREEZE/RECLAIM)
to live workers. Does NOT handle spawning, reaping, or persistence.
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from nucleus.Z_Spore.interfaces.swarm import WorkerHandle


_log = logging.getLogger(__name__)

_DEGRADED_RUNTIME_EU_CAP = 0.5


class SwarmGovernance:
    """
    Apply runtime governance actions to live swarm workers.

    Responsibility: Single — translate GovernanceAction enum values into
    runtime effects (state transitions, EU budget changes, reaping).
    """

    def __init__(
        self,
        *,
        reap_fn: Any,  # SwarmLifecycleManager.reap_by_id
        transition_fn: Any,  # SwarmLifecycleManager.update_state
        governance_state_from_handle: Any,
        governance_project_onto_handle: Any,
        events_emit: Any,  # SwarmEventEmitter.emit
    ) -> None:
        self._reap = reap_fn
        self._transition = transition_fn
        self._gs_from_handle = governance_state_from_handle
        self._gs_project = governance_project_onto_handle
        self._emit = events_emit

    def apply(
        self,
        worker_id: str,
        handle: WorkerHandle,
        action: str,
        actor_id: str,
        reason: str,
    ) -> dict[str, Any]:
        """Apply a governance action to a worker and return the result."""
        from nucleus.Z_Spore.interfaces.lineage_governance import GovernanceAction

        normalized_action = GovernanceAction(str(action).upper())

        governance_state = self._gs_from_handle(handle)
        event = governance_state.apply_action(
            normalized_action,
            actor_id=actor_id,
            reason=reason,
        )
        self._gs_project(handle, governance_state)

        runtime_effect = "status_only"
        if normalized_action is GovernanceAction.DOWNGRADE:
            handle.eu_budget = min(handle.eu_budget, _DEGRADED_RUNTIME_EU_CAP)
            # DOWNGRADE → STARVING if currently ACTIVE
            from nucleus.Z_Spore.interfaces.swarm import WorkerState
            if handle.state == WorkerState.ACTIVE:
                self._transition(worker_id, WorkerState.STARVING)
            runtime_effect = "budget_capped"
        elif normalized_action is GovernanceAction.RESTORE:
            from nucleus.Z_Spore.interfaces.swarm import WorkerState
            if handle.state == WorkerState.STARVING:
                self._transition(worker_id, WorkerState.ACTIVE)
            runtime_effect = "restored"
        elif normalized_action in (GovernanceAction.FREEZE, GovernanceAction.RECLAIM):
            runtime_effect = "reaped"
            self._reap(
                worker_id,
                reason=f"governance:{normalized_action.value.lower()}:{reason}",
            )

        self._emit(
            "worker.governance.updated",
            {
                "worker_id": worker_id,
                "action": normalized_action.value,
                "status": governance_state.status.value,
                "runtime_effect": runtime_effect,
            },
        )
        return {
            "worker_id": worker_id,
            "governance_status": governance_state.status.value,
            "runtime_effect": runtime_effect,
            "last_action": event.action.value,
            "last_reason": event.reason,
        }
