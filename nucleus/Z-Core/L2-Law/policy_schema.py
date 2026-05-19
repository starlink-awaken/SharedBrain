from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-LG01-01_meta_rules.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Policy Schema ≡ Module
# 内涵 ≝ {Policy, Schema}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, PolicySchema)}
# 功能 ⊢ {Policy_Schema, Init_Policy, Validate_Schema}
# =============================================================================

# ---
# domain: Z-Core
# layer: law
# status: active
# ---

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
