# ---
# domain: D-Execution
# layer: test
# status: active
# ---
from __future__ import annotations

from nucleus.Z_Spore.interfaces.lineage_governance import GovernanceAction, GovernanceStatus
from nucleus.Z_Spore.interfaces.swarm import WorkerHandle, WorkerState
from organs.D_Execution.organs.swarm_worker_governance_controller import (
    WorkerGovernanceController,
)


def _make_handle(worker_id: str = "worker_governance_001") -> WorkerHandle:
    return WorkerHandle(
        worker_id=worker_id,
        spore_id="test-spore",
        pid=12345,
        state=WorkerState.ACTIVE,
        eu_budget=100.0,
        eu_consumed=0.0,
        capabilities=["test.capability.*"],
        process=None,
    )


def test_rebuild_governance_state_replays_handle_history() -> None:
    handle = _make_handle()
    handle.governance_status = "ACTIVE"
    handle.governance_history = [
        {
            "action": "DOWNGRADE",
            "actor_id": "safety-monitor",
            "reason": "budget_exceeded",
            "occurred_at": "2026-03-27T10:00:00Z",
        },
        {
            "action": "RESTORE",
            "actor_id": "governance-core",
            "reason": "manual_override",
            "occurred_at": "2026-03-27T10:05:00Z",
        },
    ]

    state = WorkerGovernanceController.rebuild_governance_state(handle)

    assert state.status == GovernanceStatus.ACTIVE
    assert [event.action for event in state.history] == [
        GovernanceAction.DOWNGRADE,
        GovernanceAction.RESTORE,
    ]
    assert [event.current_status for event in state.history] == [
        GovernanceStatus.DEGRADED,
        GovernanceStatus.ACTIVE,
    ]
