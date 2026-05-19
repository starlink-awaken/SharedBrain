from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-GN01-01_differentiation_protocol.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Control Plane Roles ≡ Module
# 内涵 ≝ {Control, Plane, Roles}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, ControlPlaneRoles)}
# 功能 ⊢ {Control_Plane, Plane_Roles, Roles_Init}
# =============================================================================

# ---
# domain: nucleus
# layer: interface
# status: active
# ---

"""
Control-plane role contracts for runtime identity, capability, and policy.

These contracts complement the existing D-Memory RoleRuntimeState model by
adding the missing static role vocabulary required for control-plane decisions.
"""

from typing import Literal, NotRequired, TypedDict

BindingStrategyValue = Literal["on_demand", "long_term", "hybrid"]
PolicyEffectValue = Literal["allow", "deny", "require_approval", "observe_only"]


class RoleCapabilityRecord(TypedDict):
    """Single capability exposed by a role."""

    capability_id: str
    name: str
    domain: str
    safety_level: str
    description: NotRequired[str]


class RoleProfileRecord(TypedDict):
    """Static identity definition for a role."""

    role_id: str
    name: str
    domain: str
    default_binding_strategy: BindingStrategyValue
    capabilities: list[RoleCapabilityRecord]
    description: NotRequired[str]


class CapabilityMatrixRecord(TypedDict):
    """Normalized capability matrix for one or more roles."""

    matrix_id: str
    roles: dict[str, list[RoleCapabilityRecord]]
    created_at: str | float


class RoleBindingStateRecord(TypedDict):
    """Runtime binding state compatible with D-Memory RoleRuntimeState."""

    role_id: str
    binding_strategy: BindingStrategyValue
    current_worker: str | None
    current_task_id: str | None
    session_id: str | None
    last_active: str
    accumulated_load: float
    version: int


class RolePolicyRecord(TypedDict):
    """Runtime policy rule for a role-aware action decision."""

    role_id: str
    resource: str
    action: str
    effect: PolicyEffectValue
    reason: NotRequired[str]
    required_approval_type: NotRequired[str]


class ControlPlaneRoleContract:
    """Namespace sentinel for role contract constants and compatibility notes."""

    BINDING_STRATEGIES: list[str] = ["on_demand", "long_term", "hybrid"]
    POLICY_EFFECTS: list[str] = ["allow", "deny", "require_approval", "observe_only"]

    REQUIRED_ROLE_PROFILE_FIELDS: list[str] = [
        "role_id",
        "name",
        "domain",
        "default_binding_strategy",
        "capabilities",
    ]

    REQUIRED_CAPABILITY_MATRIX_FIELDS: list[str] = [
        "matrix_id",
        "roles",
        "created_at",
    ]

    REQUIRED_RUNTIME_STATE_FIELDS: list[str] = [
        "role_id",
        "binding_strategy",
        "current_worker",
        "current_task_id",
        "session_id",
        "last_active",
        "accumulated_load",
        "version",
    ]

    COMPATIBILITY_HINTS: dict[str, dict[str, str]] = {
        "organs.D_Memory.organs.role_runtime_state.RoleRuntimeState": {
            "role_id": "role_id",
            "current_worker": "current_worker",
            "current_task_id": "current_task_id",
            "session_id": "session_id",
            "last_active": "last_active",
            "binding_strategy": "binding_strategy",
            "accumulated_load": "accumulated_load",
            "version": "version",
        },
    }


__all__ = [
    "BindingStrategyValue",
    "CapabilityMatrixRecord",
    "ControlPlaneRoleContract",
    "PolicyEffectValue",
    "RoleBindingStateRecord",
    "RoleCapabilityRecord",
    "RolePolicyRecord",
    "RoleProfileRecord",
]
