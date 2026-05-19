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
# Test Collective Orchestration Contract ≡ Test
# 内涵 ≝ {Test, Collective, Orchestration, Contract}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestCollectiveOrchestrationContract)}
# 功能 ⊢ {Test_Collective, Collective_Orchestration, Orchestration_Init}
# =============================================================================


from nucleus.Z_Spore.interfaces.collective_orchestration import (
    CollectiveOrchestrationEnvelope,
    orchestration_from_worker_context,
    orchestration_with_status,
)
from nucleus.Z_Spore.interfaces.worker_context import (
    WorkerContext,
    read_worker_context,
    write_worker_context,
)


def test_orchestration_from_worker_context_projects_governance_surface():
    """Collective orchestration should normalize control and governance metadata."""

    ctx = WorkerContext(
        worker_id="worker-orch",
        role_id="planner",
        task_id="task-orch",
        mcp_endpoint="http://localhost:7421/mcp",
        soul_md_path="/repo/docs/archive/root_cleanup_20260428/SOUL.md",
        owner_id="@Prime",
        parent_node_id="cockpit-root",
        run_mode="collective",
        risk_tier="high",
        governance_scope="work-hive",
        control_plane="cockpit",
        controller_session_id="sess-cockpit",
        controller_node_id="cockpit-node",
        tool_permissions=["search", "plan"],
        memory_mounts=["domain:work", "shared:org"],
    )

    envelope = orchestration_from_worker_context(
        ctx,
        goal="Draft delivery plan",
        target="work-assistant",
        input_payload={"vision_id": "vision-1"},
    )

    assert envelope.orchestration_id.startswith("orch-")
    assert envelope.worker_id == "worker-orch"
    assert envelope.target == "work-assistant"
    assert envelope.control_plane == "cockpit"
    assert envelope.controller_session_id == "sess-cockpit"
    assert envelope.governance["owner_id"] == "@Prime"
    assert envelope.resources["tool_permissions"] == ["search", "plan"]


def test_worker_context_roundtrip_preserves_orchestration_payload(tmp_path):
    """WorkerContext should persist orchestration payload for external runtimes."""

    envelope = CollectiveOrchestrationEnvelope(
        orchestration_id="orch-123",
        worker_id="worker-orch",
        role_id="planner",
        task_id="task-orch",
        goal="Plan",
        target="work-assistant",
        control_plane="cockpit",
        controller_session_id="sess-cockpit",
        controller_node_id="cockpit-node",
        governance={"owner_id": "@Prime"},
        resources={"tool_permissions": ["search"]},
        input_payload={"vision_id": "vision-1"},
    )
    ctx = WorkerContext(
        worker_id="worker-orch",
        role_id="planner",
        task_id="task-orch",
        mcp_endpoint="http://localhost:7421/mcp",
        soul_md_path="/repo/docs/archive/root_cleanup_20260428/SOUL.md",
        orchestration_id=envelope.orchestration_id,
        orchestration_goal=envelope.goal,
        orchestration_target=envelope.target,
        orchestration_payload=envelope.to_dict(),
    )

    path = tmp_path / ".bos_worker_context.json"
    write_worker_context(ctx, str(path))
    loaded = read_worker_context(str(path))

    assert loaded.orchestration_id == "orch-123"
    assert loaded.orchestration_goal == "Plan"
    assert loaded.orchestration_target == "work-assistant"
    assert loaded.orchestration_payload["control_plane"] == "cockpit"


def test_orchestration_status_transition_keeps_checkpoint_resume_semantics() -> None:
    envelope = CollectiveOrchestrationEnvelope(
        orchestration_id="orch-lifecycle",
        worker_id="worker-1",
        role_id="executor",
        task_id="task-1",
        goal="Execute release gate",
        target="gate-agent",
    )

    checkpointed = orchestration_with_status(
        envelope,
        status="suspended",
        checkpoint_id="ckpt-42",
        interruption_reason="manual_approval_required",
    )
    resumed = orchestration_with_status(
        checkpointed,
        status="resumed",
        checkpoint_id="ckpt-42",
    )

    assert checkpointed.orchestration_status == "suspended"
    assert checkpointed.checkpoint_id == "ckpt-42"
    assert checkpointed.interruption["reason"] == "manual_approval_required"
    assert resumed.orchestration_status == "resumed"
    assert resumed.resume_from_checkpoint == "ckpt-42"
