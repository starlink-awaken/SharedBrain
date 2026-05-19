from __future__ import annotations

"""
---
Type: Interface
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: nucleus/interfaces
Summary: "Thin, typed ingress contracts for voice, dashboard, cockpit, and MCP surfaces."
Authority: docs/20-architecture/
Tags:
  - surface
  - ingress
  - cockpit
  - dashboard
  - voice
  - mcp
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Surface Contract ≡ Module
# 内涵 ≝ {Surface, Contract}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, SurfaceContract)}
# 功能 ⊢ {Surface_Contract, Init_Surface, Validate_Contract}
# =============================================================================



from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any


class SurfaceIngressKind(StrEnum):
    """How a surface is allowed to interact with the runtime."""

    PERCEPTION = "perception"
    OBSERVABILITY = "observability"
    SOVEREIGN_CONTROL = "sovereign_control"


class SurfaceRole(StrEnum):
    """Which runtime surface is crossing the boundary."""

    VOICE = "voice"
    DASHBOARD = "dashboard"
    COCKPIT = "cockpit"
    MCP = "mcp"


class SurfaceContractError(ValueError):
    """Raised when a surface attempts an operation outside its boundary."""


@dataclass(frozen=True)
class SurfaceContract:
    """Thin, non-canonical ingress binding for runtime surfaces."""

    surface_role: SurfaceRole
    ingress_kind: SurfaceIngressKind
    control_plane: str
    session_id: str = ""
    node_id: str = ""
    owner_id: str = ""
    hive_id: str = ""
    governance_scope: str = ""
    sovereignty_level: str = ""
    risk_tier: str = "standard"
    canonical_truth: bool = False
    metadata: dict[str, Any] = field(default_factory=dict)

    def allows_mutation(self) -> bool:
        """Return whether this surface can perform mutating control actions."""
        return self.ingress_kind is SurfaceIngressKind.SOVEREIGN_CONTROL

    def require(self, *allowed: SurfaceIngressKind, operation: str) -> None:
        """Raise when the contract is used outside its allowed ingress kinds."""
        if self.ingress_kind not in allowed:
            expected = ", ".join(kind.value for kind in allowed)
            raise SurfaceContractError(
                f"{operation} requires ingress kind {expected}; got {self.ingress_kind.value}"
            )

    def to_dict(self) -> dict[str, Any]:
        """Project the contract to a serializable boundary snapshot."""
        return {
            "surface_role": self.surface_role.value,
            "ingress_kind": self.ingress_kind.value,
            "canonical_truth": self.canonical_truth,
            "control_plane": self.control_plane,
            "session_id": self.session_id,
            "node_id": self.node_id,
            "owner_id": self.owner_id,
            "hive_id": self.hive_id,
            "governance_scope": self.governance_scope,
            "sovereignty_level": self.sovereignty_level,
            "risk_tier": self.risk_tier,
            "metadata": dict(self.metadata),
        }

    @classmethod
    def voice(
        cls,
        *,
        session_id: str = "",
        owner_id: str = "",
        metadata: dict[str, Any] | None = None,
    ) -> SurfaceContract:
        """Construct a perception-only voice surface binding."""
        return cls(
            surface_role=SurfaceRole.VOICE,
            ingress_kind=SurfaceIngressKind.PERCEPTION,
            control_plane="voice",
            session_id=session_id,
            owner_id=owner_id,
            metadata=dict(metadata or {}),
        )

    @classmethod
    def dashboard(
        cls,
        *,
        session_id: str = "",
        owner_id: str = "",
        metadata: dict[str, Any] | None = None,
    ) -> SurfaceContract:
        """Construct a read-only dashboard surface binding."""
        return cls(
            surface_role=SurfaceRole.DASHBOARD,
            ingress_kind=SurfaceIngressKind.OBSERVABILITY,
            control_plane="dashboard",
            session_id=session_id,
            owner_id=owner_id,
            metadata=dict(metadata or {}),
        )

    @classmethod
    def cockpit(
        cls,
        *,
        session_id: str,
        node_id: str,
        owner_id: str = "",
        hive_id: str = "",
        governance_scope: str = "",
        sovereignty_level: str = "",
        risk_tier: str = "standard",
        control_plane: str = "cockpit",
        metadata: dict[str, Any] | None = None,
    ) -> SurfaceContract:
        """Construct a sovereign cockpit control binding."""
        return cls(
            surface_role=SurfaceRole.COCKPIT,
            ingress_kind=SurfaceIngressKind.SOVEREIGN_CONTROL,
            control_plane=control_plane,
            session_id=session_id,
            node_id=node_id,
            owner_id=owner_id,
            hive_id=hive_id,
            governance_scope=governance_scope,
            sovereignty_level=sovereignty_level,
            risk_tier=risk_tier,
            metadata=dict(metadata or {}),
        )

    @classmethod
    def mcp(
        cls,
        *,
        ingress_kind: SurfaceIngressKind,
        session_id: str = "",
        node_id: str = "",
        owner_id: str = "",
        hive_id: str = "",
        governance_scope: str = "",
        sovereignty_level: str = "",
        risk_tier: str = "standard",
        control_plane: str = "mcp",
        metadata: dict[str, Any] | None = None,
    ) -> SurfaceContract:
        """Construct an MCP ingress binding without promoting it to truth."""
        return cls(
            surface_role=SurfaceRole.MCP,
            ingress_kind=ingress_kind,
            control_plane=control_plane,
            session_id=session_id,
            node_id=node_id,
            owner_id=owner_id,
            hive_id=hive_id,
            governance_scope=governance_scope,
            sovereignty_level=sovereignty_level,
            risk_tier=risk_tier,
            metadata=dict(metadata or {}),
        )


__all__ = [
    "SurfaceContract",
    "SurfaceContractError",
    "SurfaceIngressKind",
    "SurfaceRole",
]
