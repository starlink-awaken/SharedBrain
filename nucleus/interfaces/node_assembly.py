from __future__ import annotations

"""
---
Type: Interface
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: nucleus/interfaces
Summary: "Node assembly contract - normalized node spec built from role templates, mounts, and governance defaults."
Authority: docs/20-architecture/protocols/node-assembly-contract.md
Tags:
  - node-assembly
  - template
  - mounts
  - governance
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Node Assembly ≡ Module
# 内涵 ≝ {Node, Assembly}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, NodeAssembly)}
# 功能 ⊢ {Node_Assembly, Init_Node, Validate_Assembly}
# =============================================================================



from dataclasses import dataclass, field
from typing import Any

from nucleus.interfaces.hive_node import HiveNode
from nucleus.interfaces.lineage_governance import LineageRecord
from nucleus.interfaces.memory_mount import MemoryMount
from nucleus.interfaces.node_identity import NodeIdentity
from nucleus.interfaces.worker_context import WorkerContext


def _normalize_mounts(memory_mounts: list[MemoryMount] | list[str] | None) -> list[str]:
    """Normalize memory mounts into string identifiers for runtime use."""
    if not memory_mounts:
        return []
    normalized: list[str] = []
    for mount in memory_mounts:
        if isinstance(mount, MemoryMount):
            normalized.append(mount.mount_id)
        else:
            normalized.append(str(mount))
    return normalized


@dataclass
class NodeAssemblySpec:
    """Normalized node specification produced by the first assembly flow."""

    role_id: str
    template_id: str
    template_version: str
    created_by: str
    owner_id: str = ""
    parent_node_id: str = ""
    hive_id: str = ""
    sovereignty_level: str = ""
    identity_profile: dict[str, Any] = field(default_factory=dict)
    persona_profile: dict[str, Any] = field(default_factory=dict)
    skill_bundle: list[str] = field(default_factory=list)
    tool_bundle: list[str] = field(default_factory=list)
    memory_mounts: list[str] = field(default_factory=list)
    governance: dict[str, Any] = field(default_factory=dict)

    def to_worker_context(
        self,
        *,
        worker_id: str,
        task_id: str,
        mcp_endpoint: str,
        soul_md_path: str,
        task_payload: dict[str, Any] | None = None,
    ) -> WorkerContext:
        """Materialize the assembly spec as a runtime WorkerContext."""
        payload = dict(task_payload or {})
        governance_scope = str(self.governance.get("scope", self.hive_id))
        return WorkerContext(
            worker_id=worker_id,
            role_id=self.role_id,
            task_id=task_id,
            mcp_endpoint=mcp_endpoint,
            soul_md_path=soul_md_path,
            task_payload=payload,
            owner_id=self.owner_id,
            parent_node_id=self.parent_node_id,
            hive_id=self.hive_id,
            run_mode="collective",
            risk_tier=str(self.governance.get("risk_tier", "standard")),
            governance_scope=governance_scope,
            sovereignty_level=self.sovereignty_level,
            governance_status=str(self.governance.get("status", "")),
            governance_history=list(self.governance.get("history", [])),
            assembly_id=f"{self.template_id}:{self.template_version}:{created_worker_context_id(worker_id, task_id)}",
            template_id=self.template_id,
            template_version=self.template_version,
            skill_bundle=list(self.skill_bundle),
            persona_profile=dict(self.persona_profile),
            escalation_target=str(self.governance.get("escalation_target", self.parent_node_id)),
            runtime_permissions=dict(self.governance.get("runtime_permissions", {})),
            orchestration_goal=str(payload.get("goal", "")),
            orchestration_target=str(payload.get("target", "")),
            tool_permissions=list(self.tool_bundle),
            memory_mounts=list(self.memory_mounts),
        )

    def to_hive_node(self, *, node_id: str) -> HiveNode:
        """Project the assembly spec into the canonical HiveNode schema."""
        return HiveNode(
            node_id=node_id,
            role_id=self.role_id,
            owner_id=self.owner_id,
            parent_node_id=self.parent_node_id,
            hive_id=self.hive_id,
            run_mode="collective",
            risk_tier=str(self.governance.get("risk_tier", "standard")),
            governance_scope=str(self.governance.get("scope", self.hive_id)),
            sovereignty_level=self.sovereignty_level,
            identity_profile=dict(self.identity_profile),
            persona_profile=dict(self.persona_profile),
            skill_bundle=list(self.skill_bundle),
            tool_bundle=list(self.tool_bundle),
            memory_mounts=list(self.memory_mounts),
            governance=dict(self.governance),
            lineage={
                "template_id": self.template_id,
                "template_version": self.template_version,
                "created_by": self.created_by,
                "hive_id": self.hive_id,
            },
            runtime_state={"status": self.governance.get("status", "ASSEMBLED")},
        )

    def instantiate_lineage(self, node_id: str) -> LineageRecord:
        """Instantiate a lineage record for a concrete node instance."""
        identity = NodeIdentity(
            node_id=node_id,
            role_id=self.role_id,
            owner_id=self.owner_id,
            parent_node_id=self.parent_node_id,
            run_mode="collective",
            risk_tier=str(self.governance.get("risk_tier", "standard")),
            governance_scope=str(self.governance.get("scope", self.hive_id)),
            source_type="node_assembly",
        )
        return LineageRecord.from_node_identity(
            identity,
            template_id=self.template_id,
            template_version=self.template_version,
            created_by=self.created_by,
            hive_id=self.hive_id,
        )


def assemble_node_from_agent_role(
    role: Any,
    *,
    memory_mounts: list[MemoryMount] | list[str] | None = None,
    parent_node_id: str = "",
    hive_id: str = "",
    created_by: str = "",
) -> NodeAssemblySpec:
    """Build a node assembly spec from an AgentRole-like object."""
    assembly_getter = getattr(role, "to_assembly_contract", None)
    if callable(assembly_getter):
        assembly = assembly_getter() or {}
    else:
        assembly = getattr(role, "assembly_contract", {}) or {}
    identity_profile = dict(assembly.get("identity_profile", {}))
    governance = dict(assembly.get("governance", {}))
    owner_id = str(identity_profile.get("owner_id", role.owner_id))
    effective_mounts = memory_mounts
    if effective_mounts is None:
        effective_mounts = assembly.get("memory_mounts", [])
    return NodeAssemblySpec(
        role_id=str(role.role_id),
        template_id=str(role.role_id),
        template_version=str(role.version),
        created_by=created_by,
        owner_id=owner_id,
        parent_node_id=parent_node_id,
        hive_id=hive_id,
        sovereignty_level=str(
            identity_profile.get(
                "sovereignty_level",
                governance.get("sovereignty_level", ""),
            )
        ),
        identity_profile=identity_profile,
        persona_profile=dict(assembly.get("persona_profile", {})),
        skill_bundle=list(assembly.get("skill_bundle", role.capabilities)),
        tool_bundle=list(assembly.get("tool_bundle", [])),
        memory_mounts=_normalize_mounts(effective_mounts),
        governance=governance,
    )


def assemble_node_from_profile(
    profile: Any,
    *,
    parent_node_id: str = "",
    hive_id: str = "",
    created_by: str = "",
) -> NodeAssemblySpec:
    """Build a node assembly spec from a RoleProfile-like object."""
    assembly = profile.to_assembly_contract()
    identity_profile = dict(assembly.get("identity_profile", {}))
    governance = dict(assembly.get("governance", {}))
    return NodeAssemblySpec(
        role_id=str(profile.role_id),
        template_id=str(profile.role_id),
        template_version=str(getattr(profile, "version", "1.0.0")),
        created_by=created_by,
        owner_id=str(profile.metadata.get("owner_id", "")),
        parent_node_id=parent_node_id,
        hive_id=hive_id,
        sovereignty_level=str(
            identity_profile.get(
                "sovereignty_level",
                governance.get("sovereignty_level", ""),
            )
        ),
        identity_profile=identity_profile,
        persona_profile=dict(assembly.get("persona_profile", {})),
        skill_bundle=list(assembly.get("skill_bundle", [])),
        tool_bundle=list(assembly.get("tool_bundle", [])),
        memory_mounts=_normalize_mounts(assembly.get("memory_mounts", [])),
        governance=governance,
    )


def created_worker_context_id(worker_id: str, task_id: str) -> str:
    """Return a deterministic runtime assembly suffix for the worker context."""
    return f"{worker_id}:{task_id}"
