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
# Test Policy Schema ≡ Test
# 内涵 ≝ {Test, Policy, Schema}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestPolicySchema)}
# 功能 ⊢ {Test_Policy, Policy_Schema, Schema_Init}
# =============================================================================

# ---
# domain: Z-Core
# layer: law
# status: active
# ---
"""Tests for policy_schema — PolicyDefinition, PolicyRule, PolicyEvaluation."""

from nucleus.Z_Core.L2_Law.policy_schema import (
    PolicyDefinition,
    PolicyEvaluation,
    PolicyRule,
)

# ---------------------------------------------------------------------------
# PolicyRule dataclass
# ---------------------------------------------------------------------------

class TestPolicyRule:
    def test_creation(self) -> None:
        rule = PolicyRule(rule_id="r1", condition="cpu > 80", action="deny")
        assert rule.rule_id == "r1"
        assert rule.condition == "cpu > 80"
        assert rule.action == "deny"

    def test_default_priority(self) -> None:
        rule = PolicyRule("r2", "always", "allow")
        assert rule.priority == 0

    def test_custom_priority(self) -> None:
        rule = PolicyRule("r3", "always", "escalate", priority=10)
        assert rule.priority == 10

    def test_equality(self) -> None:
        a = PolicyRule("r4", "cond", "allow", 1)
        b = PolicyRule("r4", "cond", "allow", 1)
        assert a == b

    def test_inequality_different_id(self) -> None:
        a = PolicyRule("r4", "cond", "allow")
        b = PolicyRule("r5", "cond", "allow")
        assert a != b

    def test_action_values(self) -> None:
        for action in ("allow", "deny", "escalate"):
            rule = PolicyRule("r", "c", action)
            assert rule.action == action


# ---------------------------------------------------------------------------
# PolicyDefinition dataclass
# ---------------------------------------------------------------------------

class TestPolicyDefinition:
    def test_creation_required(self) -> None:
        rules = [PolicyRule("r1", "true", "allow")]
        pd = PolicyDefinition(
            policy_id="pol-1",
            name="test-policy",
            version="1.0.0",
            rules=rules,
        )
        assert pd.policy_id == "pol-1"
        assert pd.name == "test-policy"
        assert pd.version == "1.0.0"
        assert pd.rules == rules

    def test_default_scope(self) -> None:
        pd = PolicyDefinition("p", "n", "1", [])
        assert pd.scope == "global"

    def test_default_enabled(self) -> None:
        pd = PolicyDefinition("p", "n", "1", [])
        assert pd.enabled is True

    def test_custom_scope_and_disabled(self) -> None:
        pd = PolicyDefinition("p", "n", "1", [], scope="org", enabled=False)
        assert pd.scope == "org"
        assert pd.enabled is False

    def test_multiple_rules(self) -> None:
        rules = [
            PolicyRule("r1", "a", "allow"),
            PolicyRule("r2", "b", "deny"),
            PolicyRule("r3", "c", "escalate"),
        ]
        pd = PolicyDefinition("p", "n", "1", rules)
        assert len(pd.rules) == 3

    def test_equality(self) -> None:
        rules = [PolicyRule("r1", "c", "allow")]
        a = PolicyDefinition("p1", "n", "1", rules)
        b = PolicyDefinition("p1", "n", "1", rules)
        assert a == b


# ---------------------------------------------------------------------------
# PolicyEvaluation dataclass
# ---------------------------------------------------------------------------

class TestPolicyEvaluation:
    def test_creation_required(self) -> None:
        ev = PolicyEvaluation(policy_id="p1", passed=True)
        assert ev.policy_id == "p1"
        assert ev.passed is True

    def test_default_matched_rules(self) -> None:
        ev = PolicyEvaluation("p1", True)
        assert ev.matched_rules == []

    def test_default_reason(self) -> None:
        ev = PolicyEvaluation("p1", False)
        assert ev.reason == ""

    def test_matched_rules_isolation(self) -> None:
        a = PolicyEvaluation("p1", True)
        b = PolicyEvaluation("p2", False)
        a.matched_rules.append("r1")
        assert b.matched_rules == []

    def test_full_fields(self) -> None:
        ev = PolicyEvaluation(
            policy_id="p1",
            passed=False,
            matched_rules=["r1", "r2"],
            reason="quota exceeded",
        )
        assert len(ev.matched_rules) == 2
        assert ev.reason == "quota exceeded"

    def test_passed_true_and_false(self) -> None:
        assert PolicyEvaluation("p", True).passed is True
        assert PolicyEvaluation("p", False).passed is False
