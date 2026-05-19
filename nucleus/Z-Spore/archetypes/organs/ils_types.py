from __future__ import annotations

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Authority: AGENTS.md
Layer: L0-L2
Summary: 'ILS archetype shared enums, DTOs, and errors.'
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Ils Types ≡ Module
# 内涵 ≝ {Ils, Types}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, IlsTypes)}
# 功能 ⊢ {Ils_Types, Init_Ils, Validate_Types}
# =============================================================================



import time
from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any


class DecisionEnum(StrEnum):
    PERMIT = "permit"
    DENY = "deny"
    CONDITIONAL = "conditional"


class RiskLevel(StrEnum):
    SAFE = "safe"
    RISKY = "risky"
    CRITICAL = "critical"


class EventType(StrEnum):
    AUTHORIZATION = "authorization"
    GOVERNANCE = "governance"
    VALIDATION = "validation"
    RISK_ASSESSMENT = "risk_assessment"
    SYSTEM = "system"


@dataclass
class ActionIntent:
    id: str
    actor: str
    target_path: str
    operation: str
    target_layer: int
    actor_layer: int
    reversible: bool = True
    priority: int = 2
    context: dict[str, Any] = field(default_factory=dict)


@dataclass
class AuthorizationResult:
    decision: DecisionEnum
    reason: str
    rule_id: str
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class GovernanceDecision:
    permitted: bool
    policies_applied: list[str] = field(default_factory=list)
    constraints_violated: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def reason(self) -> str:
        if self.constraints_violated:
            return f"Violated: {', '.join(self.constraints_violated)}"
        return "permitted"


@dataclass
class ValidationResult:
    valid: bool
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    sanitized_data: Any = None
    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def violations(self) -> list[str]:
        return self.errors


@dataclass
class RiskAssessment:
    risk_level: RiskLevel
    score: float
    factors: list[str] = field(default_factory=list)
    remediation: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class Event:
    id: str
    event_type: EventType
    actor: str
    action: str
    target: str
    status: str
    details: dict[str, Any] = field(default_factory=dict)
    timestamp: float = field(default_factory=time.time)


class AuthorizationError(Exception):
    """Raised when an action is denied by the LAW pillar."""


class ValidationError(Exception):
    """Raised when content fails governance validation."""
