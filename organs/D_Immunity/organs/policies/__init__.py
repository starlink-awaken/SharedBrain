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
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================

# ---
# domain: D-Immunity
# layer: organ
# status: active
# ---

# D-Immunity security policies package.
import enum
from dataclasses import dataclass, field
from datetime import UTC, datetime


class PolicyVerdict(enum.Enum):
    """Policy evaluation verdict."""

    ALLOW = "allow"
    DENY = "deny"
    WARN = "warn"


@dataclass(frozen=True, slots=True)
class PolicyResult:
    """Immutable result of a policy evaluation."""

    verdict: PolicyVerdict
    policy_name: str
    reason: str
    timestamp: datetime = field(default_factory=lambda: datetime.now(UTC))
    metadata: dict = field(default_factory=dict)

    @property
    def allowed(self) -> bool:
        return self.verdict == PolicyVerdict.ALLOW

    @property
    def denied(self) -> bool:
        return self.verdict == PolicyVerdict.DENY


__all__ = [
    "PolicyResult",
    "PolicyVerdict",
    "RateLimitPolicy",
    "InputSanitizerPolicy",
    "PrivilegeEscalationPolicy",
    "SessionTimeoutPolicy",
    "ResourceQuotaPolicy",
    "AuditTrailPolicy",
    "NetworkIsolationPolicy",
    "SecretRotationPolicy",
    "IntegrityCheckPolicy",
    "AnomalyDetectionPolicy",
    "FaultTolerancePolicy",
]


def __getattr__(name: str) -> type[object]:
    if name == "AnomalyDetectionPolicy":
        from organs.D_Immunity.organs.policies.anomaly_detection_policy import (
            AnomalyDetectionPolicy,
        )

        return AnomalyDetectionPolicy
    if name == "AuditTrailPolicy":
        from organs.D_Immunity.organs.policies.audit_trail_policy import AuditTrailPolicy

        return AuditTrailPolicy
    if name == "InputSanitizerPolicy":
        from organs.D_Immunity.organs.policies.input_sanitizer_policy import InputSanitizerPolicy

        return InputSanitizerPolicy
    if name == "IntegrityCheckPolicy":
        from organs.D_Immunity.organs.policies.integrity_check_policy import IntegrityCheckPolicy

        return IntegrityCheckPolicy
    if name == "NetworkIsolationPolicy":
        from organs.D_Immunity.organs.policies.network_isolation_policy import (
            NetworkIsolationPolicy,
        )

        return NetworkIsolationPolicy
    if name == "PrivilegeEscalationPolicy":
        from organs.D_Immunity.organs.policies.privilege_escalation_policy import (
            PrivilegeEscalationPolicy,
        )

        return PrivilegeEscalationPolicy
    if name == "RateLimitPolicy":
        from organs.D_Immunity.organs.policies.rate_limit_policy import RateLimitPolicy

        return RateLimitPolicy
    if name == "ResourceQuotaPolicy":
        from organs.D_Immunity.organs.policies.resource_quota_policy import ResourceQuotaPolicy

        return ResourceQuotaPolicy
    if name == "SecretRotationPolicy":
        from organs.D_Immunity.organs.policies.secret_rotation_policy import SecretRotationPolicy

        return SecretRotationPolicy
    if name == "SessionTimeoutPolicy":
        from organs.D_Immunity.organs.policies.session_timeout_policy import SessionTimeoutPolicy

        return SessionTimeoutPolicy
    if name == "FaultTolerancePolicy":
        from organs.D_Immunity.organs.policies.fault_tolerance_policy import FaultTolerancePolicy

        return FaultTolerancePolicy
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
