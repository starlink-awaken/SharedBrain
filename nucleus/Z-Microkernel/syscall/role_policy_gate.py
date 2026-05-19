from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Role Policy Gate ≡ Module
# 内涵 ≝ {Role, Policy, Gate}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, RolePolicyGate)}
# 功能 ⊢ {Role_Policy, Policy_Gate, Gate_Init}
# =============================================================================

# ---
# domain: nucleus
# layer: microkernel
# status: active
# ---

"""
Role-aware runtime gate for BOS resources.

This module provides a small syscall-level policy evaluator that consumes
contract-layer role state and policy records. It does not import any organ
implementation and therefore preserves the nucleus -> organs dependency rule.
"""

from dataclasses import dataclass

from nucleus.Z_Spore.interfaces.bos_uri_parser import match_bos_pattern
from nucleus.Z_Spore.interfaces.contracts import RoleBindingStateRecord, RolePolicyRecord


@dataclass(frozen=True)
class RolePolicyDecision:
    """Normalized result of a role policy check."""

    allowed: bool
    effect: str
    reason: str
    requires_approval: bool = False
    approval_type: str = ""


class RolePolicyGate:
    """Evaluate role-aware access policies against BOS resources and actions."""

    def evaluate(
        self,
        role_state: RoleBindingStateRecord | None,
        policies: list[RolePolicyRecord],
        *,
        resource: str,
        action: str,
    ) -> RolePolicyDecision:
        if role_state is None:
            return RolePolicyDecision(
                allowed=False,
                effect="deny",
                reason="missing role runtime state",
            )

        role_id = role_state["role_id"]
        matched = [
            policy
            for policy in policies
            if policy["role_id"] == role_id
            and self._matches(policy, resource=resource, action=action)
        ]
        if not matched:
            return RolePolicyDecision(
                allowed=False,
                effect="deny",
                reason=f"no matching policy for role '{role_id}'",
            )

        for policy in matched:
            effect = policy["effect"]
            if effect == "deny":
                return RolePolicyDecision(
                    allowed=False,
                    effect=effect,
                    reason=policy.get("reason", "explicit deny"),
                )

        for policy in matched:
            effect = policy["effect"]
            if effect == "require_approval":
                return RolePolicyDecision(
                    allowed=False,
                    effect=effect,
                    reason=policy.get("reason", "approval required"),
                    requires_approval=True,
                    approval_type=policy.get("required_approval_type", ""),
                )
            if effect == "observe_only":
                return RolePolicyDecision(
                    allowed=True,
                    effect=effect,
                    reason=policy.get("reason", "observe-only access"),
                )
            if effect == "allow":
                return RolePolicyDecision(
                    allowed=True,
                    effect=effect,
                    reason=policy.get("reason", "explicit allow"),
                )

        return RolePolicyDecision(
            allowed=False,
            effect="deny",
            reason=f"unsupported policy effect for role '{role_id}'",
        )

    @staticmethod
    def _matches(policy: RolePolicyRecord, *, resource: str, action: str) -> bool:
        action_match = policy["action"] in {"*", action}
        if not action_match:
            return False
        return match_bos_pattern(policy["resource"], resource)


__all__ = ["RolePolicyDecision", "RolePolicyGate"]
