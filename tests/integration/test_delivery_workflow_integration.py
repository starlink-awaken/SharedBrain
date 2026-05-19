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
# Test Delivery Workflow Integration ≡ Test
# 内涵 ≝ {Test, Delivery, Workflow, Integration}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestDeliveryWorkflowIntegration)}
# 功能 ⊢ {Test_Delivery, Delivery_Workflow, Workflow_Init}
# =============================================================================

# ---
# domain: nucleus
# layer: test
# status: active
# ---

from organs.D_Economy.organs.reward_bridge import RewardBridge
from organs.D_Governance.organs.harvest_scheduler import HarvestScheduler
from organs.D_Governance.organs.retrospective import RetrospectiveEngine
from organs.D_Governance.organs.workflow_engine import GateReview, WorkflowEngine, WorkflowPhase


def test_delivery_demo_slice(monkeypatch, tmp_path) -> None:
    monkeypatch.setenv("BOS_ROOT", str(tmp_path))

    workflow = WorkflowEngine(
        name="delivery-demo-slice",
        description="Task -> verify -> reward -> retro -> harvest",
    )

    with workflow.phase(WorkflowPhase.OBSERVE) as ctx:
        ctx.record("task_id", "task-delivery-001")
        ctx.record("goal", "Ship a validated delivery slice")

    with workflow.phase(WorkflowPhase.PLAN) as ctx:
        workstream = ctx.add_workstream(
            "ws-delivery-slice",
            "Delivery slice implementation",
            owner="@Builder",
            tasks=["execute task", "verify output", "reward owner", "record retro"],
        )

    with workflow.phase(WorkflowPhase.EXECUTE):
        workstream.start()
        workstream.complete(commit="demo-delivery-slice", tests_added=1)

    gate = GateReview(
        phase_name="verify",
        test_count=1,
        test_baseline=0,
        ruff_errors=0,
        notes=["Delivery artifact validated"],
    )
    assert gate.check_gate(min_tests_added=1, max_ruff_errors=0) is True
    workflow.add_gate_review(gate)

    with workflow.phase(WorkflowPhase.VERIFY) as ctx:
        ctx.record("verification_passed", gate.passed)
        ctx.record("deliverable_id", "deliverable-delivery-001")

    reward_bridge = RewardBridge()
    reward_bridge.register_reward_source("delivery")
    reward = reward_bridge.distribute_reward(
        "@Builder",
        8.0,
        "Validated delivery slice completed",
        domain="delivery",
    )
    assert reward.amount == 8.0
    assert reward_bridge.total_rewarded("@Builder") == 8.0

    retro_engine = RetrospectiveEngine()
    retro_entry = retro_engine.record(
        iteration_id=workflow.workflow_id,
        what_worked=["verify gate passed", "reward recorded"],
        what_failed=[],
        lessons=["Validated deliverables should trigger rewards automatically"],
        recommendations=["Harvest retrospectives after every verified delivery"],
    )
    assert retro_entry.iteration_id == workflow.workflow_id

    with workflow.phase(WorkflowPhase.LEARN) as ctx:
        ctx.record("retro_entry_id", retro_entry.id)
        ctx.record("reward_agent_id", reward.agent_id)

    harvester = HarvestScheduler()
    harvested = harvester.harvest_retrospectives(limit=10)
    assert harvested
    assert any(entry.source_id == retro_entry.id for entry in harvested)

    summary = workflow.get_summary()
    assert summary["phases_completed"] == ["observe", "plan", "execute", "verify", "learn"]
    assert summary["gate_reviews"] == 1
    assert summary["total_tests_added"] == 1
