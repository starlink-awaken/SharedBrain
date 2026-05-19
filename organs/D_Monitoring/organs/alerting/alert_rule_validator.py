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
# Alert Rule Validator ≡ Validator
# 内涵 ≝ {Alert, Rule, Validator}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, AlertRuleValidator)}
# 功能 ⊢ {Alert_Rule, Rule_Validator, Validator_Init}
# =============================================================================

# ---
# domain: D-Monitoring
# layer: organ
# status: active
# ---

from dataclasses import dataclass, field
from typing import Any

_VALID_SEVERITIES = {"critical", "warning", "info"}
_VALID_CONDITIONS = {"gt", "lt", "gte", "lte", "eq", "ne"}


@dataclass
class AlertRule:
    rule_id: str
    name: str
    condition: str
    threshold: float
    severity: str
    metric: str
    window_seconds: int
    enabled: bool = True


@dataclass
class ValidationResult:
    valid: bool
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


class AlertRuleValidator:
    """Validates, tests, and detects conflicts in alert rules."""

    def __init__(self) -> None:
        self._rules: dict[str, AlertRule] = {}

    def initialize(self) -> None:
        return None

    def shutdown(self) -> None:
        self._rules.clear()

    def validate_access(self, operation: str, context: dict[str, Any]) -> bool:
        return True

    def get_metadata(self) -> dict[str, Any]:
        return {"organ": "AlertRuleValidator", "domain": "D-Monitoring"}

    def get_registry_info(self) -> dict[str, Any]:
        return {"name": "alert_rule_validator", "version": "1.0.0"}

    # -- Public API --

    def register_rule(self, rule: AlertRule) -> None:
        self._rules[rule.rule_id] = rule

    def validate_rule(self, rule: AlertRule) -> ValidationResult:
        errors: list[str] = []
        warnings: list[str] = []

        if not rule.rule_id:
            errors.append("rule_id is required")
        if not rule.name:
            errors.append("name is required")
        if rule.condition not in _VALID_CONDITIONS:
            errors.append(
                f"Invalid condition '{rule.condition}'; "
                f"must be one of {sorted(_VALID_CONDITIONS)}"
            )
        if rule.severity not in _VALID_SEVERITIES:
            errors.append(
                f"Invalid severity '{rule.severity}'; "
                f"must be one of {sorted(_VALID_SEVERITIES)}"
            )
        if rule.window_seconds <= 0:
            errors.append("window_seconds must be positive")
        if not rule.metric:
            errors.append("metric is required")

        if rule.window_seconds > 86400:
            warnings.append("Window exceeds 24h — may be slow to evaluate")
        if not rule.enabled:
            warnings.append("Rule is disabled")

        return ValidationResult(valid=len(errors) == 0, errors=errors, warnings=warnings)

    def test_rule(self, rule: AlertRule, sample_data: list[float]) -> bool:
        if not sample_data:
            return False
        ops = {
            "gt": lambda v, t: v > t,
            "lt": lambda v, t: v < t,
            "gte": lambda v, t: v >= t,
            "lte": lambda v, t: v <= t,
            "eq": lambda v, t: v == t,
            "ne": lambda v, t: v != t,
        }
        op = ops.get(rule.condition)
        if op is None:
            return False
        return any(op(v, rule.threshold) for v in sample_data)

    def detect_conflicts(
        self, rules: list[AlertRule] | None = None
    ) -> list[tuple[str, str, str]]:
        all_rules = rules if rules is not None else list(self._rules.values())
        conflicts: list[tuple[str, str, str]] = []
        for i, r1 in enumerate(all_rules):
            for r2 in all_rules[i + 1 :]:
                if r1.metric != r2.metric:
                    continue
                if r1.condition == r2.condition and r1.threshold == r2.threshold:
                    conflicts.append(
                        (r1.rule_id, r2.rule_id, "duplicate condition and threshold")
                    )
                elif _conditions_contradict(r1.condition, r2.condition, r1.threshold, r2.threshold):
                    conflicts.append(
                        (r1.rule_id, r2.rule_id, "contradictory conditions")
                    )
        return conflicts

    def get_coverage_gaps(self, metrics: list[str]) -> list[str]:
        covered = {r.metric for r in self._rules.values() if r.enabled}
        return [m for m in metrics if m not in covered]

    def list_rules(self, severity: str | None = None) -> list[AlertRule]:
        if severity is None:
            return list(self._rules.values())
        return [r for r in self._rules.values() if r.severity == severity]


def _conditions_contradict(
    cond1: str, cond2: str, thresh1: float, thresh2: float
) -> bool:
    opposites = {("gt", "lt"), ("gte", "lte")}
    pair = (cond1, cond2)
    if pair in opposites or (pair[1], pair[0]) in opposites:
        if thresh1 == thresh2:
            return True
    return False
