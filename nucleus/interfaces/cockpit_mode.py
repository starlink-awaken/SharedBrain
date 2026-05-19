from __future__ import annotations

"""
---
Type: Interface
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: nucleus/interfaces
Summary: "Cockpit mode contract - control-plane binding from possession sessions into collective workers."
Authority: docs/20-architecture/protocols/cockpit-mode-contract.md
Tags:
  - cockpit
  - possession
  - collective
  - control-plane
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Cockpit Mode ≡ Module
# 内涵 ≝ {Cockpit, Mode}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, CockpitMode)}
# 功能 ⊢ {Cockpit_Mode, Init_Cockpit, Validate_Mode}
# =============================================================================



from dataclasses import replace

from nucleus.interfaces.possession import PossessionSession
from nucleus.interfaces.surface_contract import SurfaceContract
from nucleus.interfaces.worker_context import WorkerContext


class CockpitModeError(RuntimeError):
    """Raised when a possession session cannot act as a cockpit controller."""


class CockpitBinding:
    """Thin control-plane binding projected from a possession session."""

    def __init__(
        self,
        *,
        controller_session_id: str,
        controller_node_id: str,
        owner_id: str = "",
        hive_id: str = "",
        governance_scope: str = "",
        sovereignty_level: str = "",
        risk_tier: str = "standard",
        control_plane: str = "cockpit",
    ) -> None:
        self.controller_session_id = controller_session_id
        self.controller_node_id = controller_node_id
        self.owner_id = owner_id
        self.hive_id = hive_id
        self.governance_scope = governance_scope
        self.sovereignty_level = sovereignty_level
        self.risk_tier = risk_tier
        self.control_plane = control_plane

    def to_env(self) -> dict[str, str]:
        """Return env vars used by externally launched workers."""
        return {
            "BOS_CONTROL_PLANE": self.control_plane,
            "BOS_CONTROLLER_SESSION_ID": self.controller_session_id,
            "BOS_CONTROLLER_NODE_ID": self.controller_node_id,
        }


def cockpit_binding_from_session(session: PossessionSession) -> CockpitBinding:
    """Create a cockpit binding from a possession session marked as cockpit mode."""
    role_context = session.role_context()
    if not role_context.get("cockpit_mode"):
        raise CockpitModeError("Possession session is not marked as cockpit_mode")

    return CockpitBinding(
        controller_session_id=session.session_id,
        controller_node_id=str(role_context.get("node_id", session.role_id)),
        owner_id=str(role_context.get("owner_id", "")),
        hive_id=str(role_context.get("hive_id", "")),
        governance_scope=str(role_context.get("governance_scope", "")),
        sovereignty_level=str(role_context.get("sovereignty_level", "")),
        risk_tier=str(role_context.get("risk_tier", "standard")),
    )


def apply_cockpit_binding(ctx: WorkerContext, binding: CockpitBinding) -> WorkerContext:
    """Project cockpit controller metadata into a worker context."""
    return replace(
        ctx,
        owner_id=ctx.owner_id or binding.owner_id,
        parent_node_id=ctx.parent_node_id or binding.controller_node_id,
        hive_id=ctx.hive_id or binding.hive_id,
        run_mode="collective",
        risk_tier=binding.risk_tier if ctx.risk_tier == "standard" else ctx.risk_tier,
        governance_scope=ctx.governance_scope or binding.governance_scope,
        sovereignty_level=ctx.sovereignty_level or binding.sovereignty_level,
        control_plane=binding.control_plane,
        controller_session_id=binding.controller_session_id,
        controller_node_id=binding.controller_node_id,
    )


def cockpit_surface_contract(binding: CockpitBinding) -> SurfaceContract:
    """Project cockpit metadata into an explicit sovereign surface contract."""
    return SurfaceContract.cockpit(
        session_id=binding.controller_session_id,
        node_id=binding.controller_node_id,
        owner_id=binding.owner_id,
        hive_id=binding.hive_id,
        governance_scope=binding.governance_scope,
        sovereignty_level=binding.sovereignty_level,
        risk_tier=binding.risk_tier,
        control_plane=binding.control_plane,
    )
