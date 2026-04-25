# ---
# domain: D-Governance
# layer: test
# status: active
# ---
from __future__ import annotations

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
