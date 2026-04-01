# ---
# domain: D-Execution
# layer: organ
# status: active
# ---
from __future__ import annotations

from typing import TYPE_CHECKING

from nucleus.Z_Spore.interfaces.swarm import WorkerHandle

if TYPE_CHECKING:
    from nucleus.Z_Spore.interfaces.lineage_governance import GovernanceState


class WorkerGovernanceController:
    """Pure governance-state projection helpers for live swarm workers."""

    @staticmethod
    def rebuild_governance_state(handle: WorkerHandle) -> GovernanceState:
        """Rebuild a GovernanceState from handle attributes."""
        from nucleus.Z_Spore.interfaces.lineage_governance import (
            GovernanceAction,
            GovernanceState,
            GovernanceStatus,
            InvalidGovernanceTransition,
        )

        status_raw = str(getattr(handle, "governance_status", "") or "ACTIVE").upper()
        try:
            status = GovernanceStatus(status_raw)
        except ValueError:
            status = GovernanceStatus.ACTIVE

        state = GovernanceState(status=status)
        history = getattr(handle, "governance_history", [])
        if not isinstance(history, list):
            return state
        if history and status is not GovernanceStatus.ACTIVE:
            state = GovernanceState()
        for item in history:
            if not isinstance(item, dict) or "action" not in item:
                continue
            try:
                state.apply_action(
                    GovernanceAction(str(item["action"]).upper()),
                    actor_id=str(item.get("actor_id", "")),
                    reason=str(item.get("reason", "")),
                    occurred_at=str(item.get("occurred_at", "")) or None,
                )
            except (InvalidGovernanceTransition, ValueError):
                continue
        if not history:
            state.status = status
        return state

    @staticmethod
    def project_onto_handle(handle: WorkerHandle, governance_state: GovernanceState) -> None:
        """Persist governance status/history back onto a live handle."""
        handle.governance_status = governance_state.status.value
        handle.governance_history = [event.to_dict() for event in governance_state.history]
