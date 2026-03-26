"""
---
Type: Interface
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: nucleus/interfaces
Summary: "External onboarding contract - normalized bootstrap payload for AgentCLI, MCP, and A2A runtimes."
Authority: docs/20-architecture/protocols/external-onboarding-contract.md
Tags:
  - onboarding
  - agent-cli
  - mcp
  - a2a
  - bootstrap
---
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

from nucleus.interfaces.worker_context import WorkerContext


@dataclass
class ExternalAgentOnboarding:
    """Normalized bootstrap payload for external execution carriers."""

    channel: str
    target: str
    worker_id: str
    role_id: str
    task_id: str
    mcp_endpoint: str
    soul_md_path: str
    owner_id: str = ""
    parent_node_id: str = ""
    run_mode: str = "collective"
    risk_tier: str = "standard"
    governance_scope: str = ""
    governance_status: str = ""
    governance_history: list[dict[str, Any]] = field(default_factory=list)
    control_plane: str = ""
    controller_session_id: str = ""
    controller_node_id: str = ""
    orchestration_goal: str = ""
    orchestration_target: str = ""
    bootstrap_payload: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serialisable mapping."""
        return asdict(self)


def onboarding_from_worker_context(
    ctx: WorkerContext,
    *,
    channel: str,
    target: str = "",
    bootstrap_payload: dict[str, Any] | None = None,
) -> ExternalAgentOnboarding:
    """Build a normalized onboarding payload from a WorkerContext."""
    payload = {
        "tool_permissions": list(ctx.tool_permissions),
        "memory_mounts": list(ctx.memory_mounts),
        "governance_status": ctx.governance_status,
        "governance_history": list(ctx.governance_history),
        "control_plane": ctx.control_plane,
        "controller_session_id": ctx.controller_session_id,
        "controller_node_id": ctx.controller_node_id,
        "orchestration_goal": ctx.orchestration_goal,
        "orchestration_target": ctx.orchestration_target,
    }
    if bootstrap_payload:
        payload.update(bootstrap_payload)

    return ExternalAgentOnboarding(
        channel=channel,
        target=target,
        worker_id=ctx.worker_id,
        role_id=ctx.role_id,
        task_id=ctx.task_id,
        mcp_endpoint=ctx.mcp_endpoint,
        soul_md_path=ctx.soul_md_path,
        owner_id=ctx.owner_id,
        parent_node_id=ctx.parent_node_id,
        run_mode=ctx.run_mode,
        risk_tier=ctx.risk_tier,
        governance_scope=ctx.governance_scope,
        governance_status=ctx.governance_status,
        governance_history=list(ctx.governance_history),
        control_plane=ctx.control_plane,
        controller_session_id=ctx.controller_session_id,
        controller_node_id=ctx.controller_node_id,
        orchestration_goal=ctx.orchestration_goal,
        orchestration_target=ctx.orchestration_target,
        bootstrap_payload=payload,
    )
