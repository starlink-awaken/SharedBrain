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
# Privilege Escalation Policy ≡ Module
# 内涵 ≝ {Privilege, Escalation, Policy}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, PrivilegeEscalationPolicy)}
# 功能 ⊢ {Privilege_Escalation, Escalation_Policy, Policy_Init}
# =============================================================================

# ---
# domain: D-Immunity
# layer: organ
# status: active
# ---

# Role hierarchy enforcement: prevents unauthorized privilege escalation.
from organs.D_Immunity.organs.policies import PolicyResult, PolicyVerdict

# Ordered lowest → highest
_ROLE_HIERARCHY: dict[str, int] = {
    "viewer": 0,
    "editor": 1,
    "admin": 2,
    "prime": 3,
}


class PrivilegeEscalationPolicy:
    """Enforce that a caller cannot assign a role higher than their own.

    The hierarchy is: viewer < editor < admin < prime.
    """

    def __init__(self, role_hierarchy: dict[str, int] | None = None) -> None:
        self._hierarchy = role_hierarchy or dict(_ROLE_HIERARCHY)

    def role_level(self, role: str) -> int:
        """Return numeric level for *role*, -1 if unknown."""
        return self._hierarchy.get(role.lower(), -1)

    def evaluate(self, context: dict) -> PolicyResult:
        """Evaluate privilege escalation attempt.

        context keys:
            caller_role : str — role of the requesting user
            target_role : str — role being assigned
            action : str — e.g. "assign_role", "access_resource"
        """
        caller_role: str = context.get("caller_role", "")
        target_role: str = context.get("target_role", "")
        action: str = context.get("action", "assign_role")

        caller_level = self.role_level(caller_role)
        target_level = self.role_level(target_role)

        if caller_level < 0:
            return PolicyResult(
                verdict=PolicyVerdict.DENY,
                policy_name="PrivilegeEscalationPolicy",
                reason=f"Unknown caller role: {caller_role!r}",
                metadata={"caller_role": caller_role, "target_role": target_role},
            )

        if target_level < 0:
            return PolicyResult(
                verdict=PolicyVerdict.DENY,
                policy_name="PrivilegeEscalationPolicy",
                reason=f"Unknown target role: {target_role!r}",
                metadata={"caller_role": caller_role, "target_role": target_role},
            )

        if target_level > caller_level:
            return PolicyResult(
                verdict=PolicyVerdict.DENY,
                policy_name="PrivilegeEscalationPolicy",
                reason=f"Privilege escalation denied: {caller_role}(L{caller_level}) cannot assign {target_role}(L{target_level})",
                metadata={"caller_role": caller_role, "target_role": target_role, "action": action},
            )

        return PolicyResult(
            verdict=PolicyVerdict.ALLOW,
            policy_name="PrivilegeEscalationPolicy",
            reason=f"Allowed: {caller_role}(L{caller_level}) → {target_role}(L{target_level})",
            metadata={"caller_role": caller_role, "target_role": target_role, "action": action},
        )
