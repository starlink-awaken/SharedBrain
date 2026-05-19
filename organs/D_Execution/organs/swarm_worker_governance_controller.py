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
# Swarm Worker Governance Controller ≡ Worker
# 内涵 ≝ {Swarm, Worker, Governance, Controller}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, SwarmWorkerGovernanceController)}
# 功能 ⊢ {Swarm_Worker, Worker_Governance, Governance_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: organ
# status: active
# ---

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
