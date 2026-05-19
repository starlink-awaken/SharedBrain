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
# Test Worker Reap Orchestrator ≡ Test
# 内涵 ≝ {Test, Worker, Reap, Orchestrator}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestWorkerReapOrchestrator)}
# 功能 ⊢ {Test_Worker, Worker_Reap, Reap_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: test
# status: active
# ---

from unittest.mock import MagicMock

from nucleus.Z_Spore.interfaces.swarm import TaskResult, WorkerBundle, WorkerHandle, WorkerState
from organs.D_Execution.organs.engine.worker_reap_orchestrator import (
    WorkerReapOrchestrator,
)


def _make_handle(worker_id: str = "worker_reap_001") -> WorkerHandle:
    return WorkerHandle(
        worker_id=worker_id,
        spore_id="test-spore",
        pid=9999,
        state=WorkerState.ACTIVE,
        eu_budget=500.0,
        eu_consumed=0.0,
        capabilities=["test.capability.*"],
        process=None,
    )


def _make_bundle(handle: WorkerHandle) -> WorkerBundle:
    results = [
        TaskResult(
            task_id="t1",
            worker_id=handle.worker_id,
            success=True,
            output="ok",
            eu_consumed=10.0,
            duration_s=1.0,
            quality_score=0.9,
        ),
        TaskResult(
            task_id="t2",
            worker_id=handle.worker_id,
            success=False,
            output="error",
            eu_consumed=15.0,
            duration_s=2.0,
            quality_score=0.4,
            error="timeout",
        ),
    ]
    return WorkerBundle(
        handle=handle,
        task_results=results,
        total_eu_consumed=25.0,
        total_tasks=2,
        successful_tasks=1,
        nectar_earned=0.0,
    )


def test_orchestrate_reap_runs_cleanup_rewards_and_crystallization() -> None:
    handle = _make_handle()
    bundle = _make_bundle(handle)
    logger = MagicMock()
    calls: list[tuple] = []

    nectar = MagicMock()
    nectar.calculate_reward.side_effect = [1.5, 2.0]
    crystal = MagicMock()
    proposal = MagicMock()
    proposal.approved = True
    proposal.omega_score = 0.87
    crystal.propose.return_value = proposal
    crystal.commit_with_bundle.return_value = True

    result = WorkerReapOrchestrator().orchestrate_reap(
        worker_id=handle.worker_id,
        reason="test_reap",
        unwatch_worker=lambda worker_id: calls.append(("unwatch", worker_id)),
        terminate_worker=lambda worker_id, reason: calls.append(
            ("terminate", worker_id, reason)
        ),
        unregister_synapse=lambda worker_id: calls.append(("unregister", worker_id)),
        build_bundle=lambda worker_id: calls.append(("build_bundle", worker_id)) or bundle,
        ensure_reward_engines=lambda: calls.append(("ensure_reward_engines",)),
        get_nectar_engine=lambda: nectar,
        get_crystal_gate=lambda: crystal,
        transition_state=lambda worker_id, new_state: calls.append(
            ("transition_state", worker_id, new_state)
        ),
        mark_reaped=lambda worker_id: calls.append(("mark_reaped", worker_id)),
        logger=logger,
    )

    assert result is bundle
    assert calls[:5] == [
        ("unwatch", handle.worker_id),
        ("terminate", handle.worker_id, "test_reap"),
        ("unregister", handle.worker_id),
        ("build_bundle", handle.worker_id),
        ("ensure_reward_engines",),
    ]
    assert ("transition_state", handle.worker_id, WorkerState.CRYSTALLIZING) in calls
    assert ("transition_state", handle.worker_id, WorkerState.REAPED) in calls
    assert calls[-1] == ("mark_reaped", handle.worker_id)

    assert nectar.calculate_reward.call_count == 2
    nectar.distribute.assert_called_once_with(handle.worker_id, 3.5)
    crystal.propose.assert_called_once_with(bundle)
    crystal.commit_with_bundle.assert_called_once_with(proposal, bundle)
    assert bundle.nectar_earned == 3.5
