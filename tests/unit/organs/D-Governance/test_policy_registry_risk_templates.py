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
# Test Policy Registry Risk Templates ≡ Test
# 内涵 ≝ {Test, Policy, Registry, Risk, Templates}
# 外延 ≝ {e | e ∈ D-Governance ∧ implements(e, TestPolicyRegistryRiskTemplates)}
# 功能 ⊢ {Test_Policy, Policy_Registry, Registry_Init}
# =============================================================================

# ---
# domain: D-Governance
# layer: test
# status: active
# ---

from organs.D_Governance.organs.policy_registry import PolicyRegistry


def test_register_risk_level_templates_creates_expected_ids() -> None:
    registry = PolicyRegistry()
    mapping = registry.register_risk_level_templates()

    assert mapping["low"] == "risk-low-policy"
    assert mapping["medium"] == "risk-medium-policy"
    assert mapping["high"] == "risk-high-policy"
    assert mapping["critical"] == "risk-critical-policy"
    assert "risk-high-policy" in registry.list_policies()


def test_enforce_risk_level_requires_approval_token_for_high() -> None:
    registry = PolicyRegistry()
    denied = registry.enforce_risk_level(
        risk_level="high",
        actor="@tester",
        action="release",
        context={"evaluation_id": "eval-1"},
    )
    allowed = registry.enforce_risk_level(
        risk_level="high",
        actor="@tester",
        action="release",
        context={"evaluation_id": "eval-1", "approval_token": "ok"},
    )

    assert denied.allowed is False
    assert "approval_token" in denied.reason
    assert allowed.allowed is True
