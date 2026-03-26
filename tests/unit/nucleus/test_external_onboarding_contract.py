from __future__ import annotations

from nucleus.interfaces.external_onboarding import (
    ExternalAgentOnboarding,
    onboarding_from_worker_context,
)
from nucleus.interfaces.worker_context import (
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
        soul_md_path="/repo/SOUL.md",
        owner_id="@Prime",
        parent_node_id="cockpit-root",
        run_mode="collective",
        risk_tier="high",
        governance_scope="work-hive",
        governance_status="DEGRADED",
        governance_history=[
            {
                "action": "DOWNGRADE",
                "actor_id": "queen-governor",
                "reason": "safe mode",
            }
        ],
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

    assert onboarding.channel == "agent_cli"
    assert onboarding.target == "codex-cli"
    assert onboarding.owner_id == "@Prime"
    assert onboarding.control_plane == "cockpit"
    assert onboarding.controller_session_id == "sess-cockpit"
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


def test_onboarding_payload_roundtrips_through_worker_context_file(tmp_path):
    """WorkerContext should persist onboarding payload for external agents."""

    onboarding = ExternalAgentOnboarding(
        channel="mcp",
        target="sharedbrain-mcp",
        worker_id="worker-ctx",
        role_id="analyst",
        task_id="task-ctx",
        mcp_endpoint="http://localhost:7421/mcp",
        soul_md_path="/repo/SOUL.md",
        bootstrap_payload={"hello": "world"},
    )
    ctx = WorkerContext(
        worker_id="worker-ctx",
        role_id="analyst",
        task_id="task-ctx",
        mcp_endpoint="http://localhost:7421/mcp",
        soul_md_path="/repo/SOUL.md",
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
