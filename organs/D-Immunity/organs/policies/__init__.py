# ---
# domain: D-Immunity
# layer: organ
# status: active
# ---
from __future__ import annotations

"""D-Immunity security policies package."""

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


from organs.D_Immunity.organs.policies.anomaly_detection_policy import AnomalyDetectionPolicy
from organs.D_Immunity.organs.policies.audit_trail_policy import AuditTrailPolicy
from organs.D_Immunity.organs.policies.input_sanitizer_policy import InputSanitizerPolicy
from organs.D_Immunity.organs.policies.integrity_check_policy import IntegrityCheckPolicy
from organs.D_Immunity.organs.policies.network_isolation_policy import NetworkIsolationPolicy
from organs.D_Immunity.organs.policies.privilege_escalation_policy import PrivilegeEscalationPolicy
from organs.D_Immunity.organs.policies.rate_limit_policy import RateLimitPolicy
from organs.D_Immunity.organs.policies.resource_quota_policy import ResourceQuotaPolicy
from organs.D_Immunity.organs.policies.secret_rotation_policy import SecretRotationPolicy
from organs.D_Immunity.organs.policies.session_timeout_policy import SessionTimeoutPolicy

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
]
