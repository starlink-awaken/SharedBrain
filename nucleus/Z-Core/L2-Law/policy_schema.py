# ---
# domain: Z-Core
# layer: law
# status: active
# ---
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class PolicyRule:
    """A single rule within a policy definition."""

    rule_id: str
    condition: str
    action: str  # "allow" | "deny" | "escalate"
    priority: int = 0


@dataclass
class PolicyDefinition:
    """Complete definition of a governance policy."""

    policy_id: str
    name: str
    version: str
    rules: list[PolicyRule]
    scope: str = "global"
    enabled: bool = True


@dataclass
class PolicyEvaluation:
    """Result of evaluating a context against a policy."""

    policy_id: str
    passed: bool
    matched_rules: list[str] = field(default_factory=list)
    reason: str = ""
