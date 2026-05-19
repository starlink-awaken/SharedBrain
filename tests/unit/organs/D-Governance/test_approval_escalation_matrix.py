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
# Test Approval Escalation Matrix ≡ Test
# 内涵 ≝ {Test, Approval, Escalation, Matrix}
# 外延 ≝ {e | e ∈ D-Governance ∧ implements(e, TestApprovalEscalationMatrix)}
# 功能 ⊢ {Test_Approval, Approval_Escalation, Escalation_Init}
# =============================================================================

# ---
# domain: D-Governance
# layer: test
# status: active
# ---

from organs.D_Governance.organs.approval_escalation_matrix import (
    EscalationMatrix,
    EscalationRule,
    RiskLevel,
)


class TestDefaultRules:
    def test_default_rules_exist(self) -> None:
        matrix = EscalationMatrix()
        for level in RiskLevel:
            rule = matrix.get_required_approvals(level)
            assert rule.risk_level == level

    def test_register_custom_rule(self) -> None:
        matrix = EscalationMatrix()
        custom = EscalationRule(
            risk_level=RiskLevel.LOW,
            required_committees=["custom-committee"],
            min_approvers=10,
            timeout_seconds=999,
            veto_allowed=True,
        )
        matrix.register_rule(custom)
        rule = matrix.get_required_approvals(RiskLevel.LOW)
        assert rule.min_approvers == 10
        assert rule.required_committees == ["custom-committee"]
        assert rule.veto_allowed is True


class TestAssessRisk:
    def test_assess_risk_low(self) -> None:
        matrix = EscalationMatrix()
        assert matrix.assess_risk("read", {}) == RiskLevel.LOW

    def test_assess_risk_critical_delete(self) -> None:
        matrix = EscalationMatrix()
        assert matrix.assess_risk("delete-resource", {}) == RiskLevel.CRITICAL

    def test_assess_risk_critical_production(self) -> None:
        matrix = EscalationMatrix()
        assert matrix.assess_risk("read", {"production": True}) == RiskLevel.CRITICAL

    def test_assess_risk_high_global_modify(self) -> None:
        matrix = EscalationMatrix()
        assert matrix.assess_risk("modify-config", {"scope": "global"}) == RiskLevel.HIGH

    def test_assess_risk_medium_modify(self) -> None:
        matrix = EscalationMatrix()
        assert matrix.assess_risk("modify-config", {"scope": "local"}) == RiskLevel.MEDIUM


class TestGetRequiredApprovals:
    def test_get_required_approvals(self) -> None:
        matrix = EscalationMatrix()
        rule = matrix.get_required_approvals(RiskLevel.HIGH)
        assert rule.min_approvers == 3
        assert "architecture-committee" in rule.required_committees
        assert "security-committee" in rule.required_committees
        assert rule.veto_allowed is True


class TestCheckApprovalComplete:
    def test_check_approval_complete_sufficient(self) -> None:
        matrix = EscalationMatrix()
        approvals = [
            {"approver": "alice", "committee": "architecture-committee", "decision": "approved"},
            {"approver": "bob", "committee": "security-committee", "decision": "approved"},
            {"approver": "carol", "committee": "security-committee", "decision": "approved"},
        ]
        assert matrix.check_approval_complete(RiskLevel.HIGH, approvals) is True

    def test_check_approval_complete_insufficient(self) -> None:
        matrix = EscalationMatrix()
        approvals = [
            {"approver": "alice", "committee": "architecture-committee", "decision": "approved"},
        ]
        assert matrix.check_approval_complete(RiskLevel.HIGH, approvals) is False


class TestIsVetoed:
    def test_is_vetoed_allowed(self) -> None:
        matrix = EscalationMatrix()
        decisions = [
            {"approver": "alice", "committee": "board", "decision": "veto"},
        ]
        assert matrix.is_vetoed(RiskLevel.CRITICAL, decisions) is True

    def test_is_vetoed_not_allowed(self) -> None:
        matrix = EscalationMatrix()
        decisions = [
            {"approver": "alice", "committee": "team-lead", "decision": "veto"},
        ]
        assert matrix.is_vetoed(RiskLevel.LOW, decisions) is False
