from __future__ import annotations

"""
---
Type: organ
Status: active
Layer: D-Immunity
Summary: Custom exception classes for the D-Immunity organ's threat and RBAC enforcement.
Owner: SharedBrain
Version: 1.0.0
Authority: organs/D-Immunity/AGENTS.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Immunity Exceptions ≡ Module
# 内涵 ≝ {Immunity, Exceptions}
# 外延 ≝ {e | e ∈ D-Immunity ∧ implements(e, ImmunityExceptions)}
# 功能 ⊢ {Immunity_Exceptions, Init_Immunity, Validate_Exceptions}
# =============================================================================


class ThreatLevelExceededError(PermissionError):
    """Raised when threat level exceeds allowed threshold."""

    def __init__(self, current_level: int, max_level: int) -> None:
        self.current_level = current_level
        self.max_level = max_level
        super().__init__(f"Threat level {current_level} exceeds max {max_level}")


class QuarantineFailedError(RuntimeError):
    """Raised when quarantine operation fails."""

    def __init__(self, agent_id: str, reason: str) -> None:
        self.agent_id = agent_id
        super().__init__(f"Quarantine of {agent_id} failed: {reason}")


class RBACViolationError(PermissionError):
    """Raised when RBAC check fails."""

    def __init__(self, agent_id: str, required_role: str) -> None:
        super().__init__(f"Agent {agent_id} lacks required role: {required_role}")
