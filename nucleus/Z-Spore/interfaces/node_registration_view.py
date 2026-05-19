from __future__ import annotations

"""
---
Type: Interface
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: nucleus/interfaces
Summary: "Node registration view - normalized registry/read-model surface across worker, onboarding, extension, and possession projections."
Authority: docs/20-architecture/protocols/hive-node-contract.md
Tags:
  - node-registration
  - hive-node
  - runtime
  - catalog
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Node Registration View ≡ Module
# 内涵 ≝ {Node, Registration, View}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, NodeRegistrationView)}
# 功能 ⊢ {Node_Registration, Registration_View, View_Init}
# =============================================================================



from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass
class NodeRegistrationView:
    """Normalized node-registration surface shared by runtime carriers."""

    node_id: str
    role_id: str
    owner_id: str = ""
    parent_node_id: str = ""
    hive_id: str = ""
    run_mode: str = "native"
    risk_tier: str = "standard"
    governance_scope: str = ""
    sovereignty_level: str = ""
    tool_permissions: list[str] = field(default_factory=list)
    memory_mounts: list[str] = field(default_factory=list)
    control_plane: str = ""
    controller_session_id: str = ""
    controller_node_id: str = ""
    template_id: str = ""
    template_version: str = ""
    source_type: str = ""
    status: str = ""

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serialisable mapping."""
        return asdict(self)

    @classmethod
    def from_runtime_projection(cls, runtime_projection: dict[str, Any]) -> NodeRegistrationView:
        """Build a registration view from a possession runtime projection."""
        node_identity = runtime_projection.get("node_identity", {})
        role_context = runtime_projection.get("role_context", {})
        if not isinstance(node_identity, dict):
            node_identity = {}
        if not isinstance(role_context, dict):
            role_context = {}

        return cls(
            node_id=str(node_identity.get("node_id", "")),
            role_id=str(
                role_context.get("role_id")
                or node_identity.get("role_id", "")
            ),
            owner_id=str(node_identity.get("owner_id", "")),
            parent_node_id=str(node_identity.get("parent_node_id", "")),
            hive_id=str(runtime_projection.get("hive_id", role_context.get("hive_id", ""))),
            run_mode=str(runtime_projection.get("run_mode", node_identity.get("run_mode", "possession"))),
            risk_tier=str(node_identity.get("risk_tier", "standard")),
            governance_scope=str(
                runtime_projection.get(
                    "governance_scope",
                    role_context.get("governance_scope", node_identity.get("governance_scope", "")),
                )
            ),
            sovereignty_level=str(
                runtime_projection.get(
                    "sovereignty_level",
                    role_context.get("sovereignty_level", ""),
                )
            ),
            tool_permissions=list(role_context.get("tool_permissions", [])),
            memory_mounts=list(role_context.get("memory_mounts", [])),
            control_plane=str(runtime_projection.get("control_plane", role_context.get("control_plane", ""))),
            controller_session_id=str(
                runtime_projection.get(
                    "controller_session_id",
                    role_context.get("controller_session_id", ""),
                )
            ),
            controller_node_id=str(
                runtime_projection.get(
                    "controller_node_id",
                    role_context.get("controller_node_id", ""),
                )
            ),
            template_id=str(runtime_projection.get("template_id", "")),
            template_version=str(runtime_projection.get("template_version", "")),
            source_type=str(runtime_projection.get("source_type", "possession_runtime_projection")),
            status=str(runtime_projection.get("status", runtime_projection.get("state", ""))),
        )
