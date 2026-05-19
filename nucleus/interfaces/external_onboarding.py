from __future__ import annotations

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
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# External Onboarding ≡ Module
# 内涵 ≝ {External, Onboarding}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, ExternalOnboarding)}
# 功能 ⊢ {External_Onboarding, Init_External, Validate_Onboarding}
# =============================================================================



from dataclasses import asdict, dataclass, field
from typing import Any

from nucleus.interfaces.hive_node import HiveNode
from nucleus.interfaces.node_registration_view import NodeRegistrationView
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
    hive_id: str = ""
    run_mode: str = "collective"
    risk_tier: str = "standard"
    governance_scope: str = ""
    sovereignty_level: str = ""
    governance_status: str = ""
    governance_history: list[dict[str, Any]] = field(default_factory=list)
    assembly_id: str = ""
    template_id: str = ""
    template_version: str = ""
    skill_bundle: list[str] = field(default_factory=list)
    persona_profile: dict[str, Any] = field(default_factory=dict)
    escalation_target: str = ""
    runtime_permissions: dict[str, Any] = field(default_factory=dict)
    control_plane: str = ""
    controller_session_id: str = ""
    controller_node_id: str = ""
    orchestration_goal: str = ""
    orchestration_target: str = ""
    bootstrap_payload: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serialisable mapping."""
        return asdict(self)

    def to_hive_node(self) -> HiveNode:
        """Project the onboarding payload into the canonical HiveNode schema."""
        return HiveNode(
            node_id=self.worker_id,
            role_id=self.role_id,
            owner_id=self.owner_id,
            parent_node_id=self.parent_node_id,
            hive_id=self.hive_id,
            run_mode=self.run_mode,
            risk_tier=self.risk_tier,
            governance_scope=self.governance_scope,
            sovereignty_level=self.sovereignty_level,
            identity_profile={
                "worker_id": self.worker_id,
                "role_id": self.role_id,
                "owner_id": self.owner_id,
            },
            persona_profile=dict(self.persona_profile),
            skill_bundle=list(self.skill_bundle),
            tool_bundle=list(self.bootstrap_payload.get("tool_permissions", [])),
            memory_mounts=list(self.bootstrap_payload.get("memory_mounts", [])),
            governance={
                "status": self.governance_status,
                "history": list(self.governance_history),
                "scope": self.governance_scope,
                "escalation_target": self.escalation_target,
                "runtime_permissions": dict(self.runtime_permissions),
            },
            lineage={
                "assembly_id": self.assembly_id,
                "template_id": self.template_id,
                "template_version": self.template_version,
                "controller_session_id": self.controller_session_id,
                "controller_node_id": self.controller_node_id,
            },
            runtime_state={
                "channel": self.channel,
                "target": self.target,
                "orchestration_goal": self.orchestration_goal,
                "orchestration_target": self.orchestration_target,
            },
        )

    def to_node_registration_view(self) -> NodeRegistrationView:
        """Project the onboarding payload into the normalized node-registration surface."""
        return NodeRegistrationView(
            node_id=self.worker_id,
            role_id=self.role_id,
            owner_id=self.owner_id,
            parent_node_id=self.parent_node_id,
            hive_id=self.hive_id,
            run_mode=self.run_mode,
            risk_tier=self.risk_tier,
            governance_scope=self.governance_scope,
            sovereignty_level=self.sovereignty_level,
            tool_permissions=list(self.bootstrap_payload.get("tool_permissions", [])),
            memory_mounts=list(self.bootstrap_payload.get("memory_mounts", [])),
            control_plane=self.control_plane,
            controller_session_id=self.controller_session_id,
            controller_node_id=self.controller_node_id,
            template_id=self.template_id,
            template_version=self.template_version,
            source_type=f"external_onboarding:{self.channel}",
            status=self.governance_status or "BOOTSTRAPPED",
        )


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
        "skill_bundle": list(ctx.skill_bundle),
        "persona_profile": dict(ctx.persona_profile),
        "governance_status": ctx.governance_status,
        "governance_history": list(ctx.governance_history),
        "sovereignty_level": ctx.sovereignty_level,
        "assembly_id": ctx.assembly_id,
        "template_id": ctx.template_id,
        "template_version": ctx.template_version,
        "escalation_target": ctx.escalation_target,
        "runtime_permissions": dict(ctx.runtime_permissions),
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
        hive_id=ctx.hive_id,
        run_mode=ctx.run_mode,
        risk_tier=ctx.risk_tier,
        governance_scope=ctx.governance_scope,
        sovereignty_level=ctx.sovereignty_level,
        governance_status=ctx.governance_status,
        governance_history=list(ctx.governance_history),
        assembly_id=ctx.assembly_id,
        template_id=ctx.template_id,
        template_version=ctx.template_version,
        skill_bundle=list(ctx.skill_bundle),
        persona_profile=dict(ctx.persona_profile),
        escalation_target=ctx.escalation_target,
        runtime_permissions=dict(ctx.runtime_permissions),
        control_plane=ctx.control_plane,
        controller_session_id=ctx.controller_session_id,
        controller_node_id=ctx.controller_node_id,
        orchestration_goal=ctx.orchestration_goal,
        orchestration_target=ctx.orchestration_target,
        bootstrap_payload=payload,
    )
