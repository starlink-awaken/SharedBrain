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
# Test Governance Observability Bridge Gate ≡ Test
# 内涵 ≝ {Test, Governance, Observability, Bridge, Gate}
# 外延 ≝ {e | e ∈ D-Governance ∧ implements(e, TestGovernanceObservabilityBridgeGate)}
# 功能 ⊢ {Test_Governance, Governance_Observability, Observability_Init}
# =============================================================================

# ---
# domain: D-Governance
# layer: test
# status: active
# ---

from organs.D_Governance.organs.audit.audit_query import AuditQueryEngine
from organs.D_Governance.organs.governance_observability_bridge import (
    GovernanceObservabilityBridge,
)


def test_evaluation_gate_auto_approval_for_low_risk(tmp_path) -> None:
    audit = AuditQueryEngine(db_path=str(tmp_path / "audit.db"))
    bridge = GovernanceObservabilityBridge(audit_query=audit)

    decision = bridge.evaluate_execution_gate(
        evaluation_id="eval-001",
        actor="@tester",
        quality_score=95.0,
        slo_score=96.0,
        risk_score=90.0,
        context={"evaluation_id": "eval-001"},
    )

    assert decision.decision == "auto_approved"
    assert decision.approval_required is False
    assert decision.approval_request_id == ""

    events = audit.query(event_type="evaluation_gate_decision", limit=1)
    assert len(events) == 1
    assert events[0].payload["decision"] == "auto_approved"


def test_evaluation_gate_routes_approval_for_critical_risk(tmp_path) -> None:
    audit = AuditQueryEngine(db_path=str(tmp_path / "audit.db"))
    bridge = GovernanceObservabilityBridge(audit_query=audit)

    decision = bridge.evaluate_execution_gate(
        evaluation_id="eval-002",
        actor="@tester",
        quality_score=60.0,
        slo_score=62.0,
        risk_score=40.0,
        context={"evaluation_id": "eval-002"},
    )

    assert decision.decision == "approval_required"
    assert decision.approval_required is True
    assert decision.approval_request_id != ""

    events = audit.query(event_type="evaluation_gate_decision", limit=1)
    assert len(events) == 1
    assert events[0].payload["approval_required"] is True
