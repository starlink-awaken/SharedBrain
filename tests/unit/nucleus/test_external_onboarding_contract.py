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
# Test External Onboarding Contract ≡ Test
# 内涵 ≝ {Test, External, Onboarding, Contract}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestExternalOnboardingContract)}
# 功能 ⊢ {Test_External, External_Onboarding, Onboarding_Init}
# =============================================================================


from nucleus.Z_Spore.interfaces.external_onboarding import (
    ExternalAgentOnboarding,
    onboarding_from_worker_context,
)
from nucleus.Z_Spore.interfaces.worker_context import (
    WorkerContext,
    read_worker_context,
    write_worker_context,
)


def test_onboarding_from_worker_context_preserves_governance_and_cockpit_surface():
    """Onboarding payload should preserve collective and cockpit metadata."""

    ctx = WorkerContext(
        worker_id="worker-onboard",
        role_id="researcher",
        task_id="task-onboard",
        mcp_endpoint="http://localhost:7421/mcp",
        soul_md_path="/repo/docs/archive/root_cleanup_20260428/SOUL.md",
        owner_id="@Prime",
        parent_node_id="cockpit-root",
        hive_id="work-hive",
        run_mode="collective",
        risk_tier="high",
        governance_scope="work-hive",
        sovereignty_level="root-delegated",
        governance_status="DEGRADED",
        governance_history=[
            {
                "action": "DOWNGRADE",
                "actor_id": "queen-governor",
                "reason": "safe mode",
            }
        ],
        assembly_id="researcher:1.0.0:worker-onboard:task-onboard",
        template_id="researcher",
        template_version="1.0.0",
        skill_bundle=["search", "analyze"],
        persona_profile={"tone": "calm"},
        escalation_target="cockpit-root",
        runtime_permissions={"approve": False},
        control_plane="cockpit",
        controller_session_id="sess-cockpit",
        controller_node_id="cockpit-node",
        orchestration_goal="Draft delivery plan",
        orchestration_target="work-assistant",
        tool_permissions=["search", "report"],
        memory_mounts=["domain:work"],
    )

    onboarding = onboarding_from_worker_context(
        ctx,
        channel="agent_cli",
        target="codex-cli",
    )
    hive_node = onboarding.to_hive_node()

    assert onboarding.channel == "agent_cli"
    assert onboarding.target == "codex-cli"
    assert onboarding.owner_id == "@Prime"
    assert onboarding.hive_id == "work-hive"
    assert onboarding.control_plane == "cockpit"
    assert onboarding.sovereignty_level == "root-delegated"
    assert onboarding.controller_session_id == "sess-cockpit"
    assert onboarding.bootstrap_payload["skill_bundle"] == ["search", "analyze"]
    assert onboarding.bootstrap_payload["governance_status"] == "DEGRADED"
    assert onboarding.bootstrap_payload["governance_history"] == [
        {
            "action": "DOWNGRADE",
            "actor_id": "queen-governor",
            "reason": "safe mode",
        }
    ]
    assert onboarding.bootstrap_payload["orchestration_goal"] == "Draft delivery plan"
    assert onboarding.bootstrap_payload["orchestration_target"] == "work-assistant"
    assert onboarding.bootstrap_payload["tool_permissions"] == ["search", "report"]
    assert hive_node.governance_scope == "work-hive"
    assert hive_node.skill_bundle == ["search", "analyze"]
    assert hive_node.lineage["template_id"] == "researcher"


def test_onboarding_payload_roundtrips_through_worker_context_file(tmp_path):
    """WorkerContext should persist onboarding payload for external agents."""

    onboarding = ExternalAgentOnboarding(
        channel="mcp",
        target="sharedbrain-mcp",
        worker_id="worker-ctx",
        role_id="analyst",
        task_id="task-ctx",
        mcp_endpoint="http://localhost:7421/mcp",
        soul_md_path="/repo/docs/archive/root_cleanup_20260428/SOUL.md",
        bootstrap_payload={"hello": "world"},
    )
    ctx = WorkerContext(
        worker_id="worker-ctx",
        role_id="analyst",
        task_id="task-ctx",
        mcp_endpoint="http://localhost:7421/mcp",
        soul_md_path="/repo/docs/archive/root_cleanup_20260428/SOUL.md",
        onboarding_channel=onboarding.channel,
        onboarding_target=onboarding.target,
        onboarding_payload=onboarding.to_dict(),
    )

    path = tmp_path / ".bos_worker_context.json"
    write_worker_context(ctx, str(path))
    loaded = read_worker_context(str(path))

    assert loaded.onboarding_channel == "mcp"
    assert loaded.onboarding_target == "sharedbrain-mcp"
    assert loaded.onboarding_payload["bootstrap_payload"] == {"hello": "world"}
