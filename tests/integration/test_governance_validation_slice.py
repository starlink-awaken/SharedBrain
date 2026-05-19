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
# Test Governance Validation Slice ≡ Test
# 内涵 ≝ {Test, Governance, Validation, Slice}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestGovernanceValidationSlice)}
# 功能 ⊢ {Test_Governance, Governance_Validation, Validation_Init}
# =============================================================================

# ---
# domain: nucleus
# layer: test
# status: active
# ---

import hashlib

from organs.D_Execution.organs.model_validator import ModelValidator, ValidationStatus
from organs.D_Governance.organs.collab_protocol import (
    ChecklistItem,
    PhaseGateReview,
    ProtocolStatus,
)
from organs.D_Governance.organs.committee import Committee
from organs.D_Governance.organs.workflow_engine import (
    GateReview,
    Retrospective,
    WorkflowEngine,
    WorkflowPhase,
)
from organs.D_Logos.organs.auto_fix_engine import AutoFixResult, FixType


def test_governance_validation_slice(tmp_path) -> None:
    model_path = tmp_path / "model.bin"
    model_path.write_text("governance-demo", encoding="utf-8")

    validator = ModelValidator(mode="strict")
    failure = validator.validate(
        str(model_path),
        "demo-model",
        expected_hash="invalid-hash",
    )
    assert failure.status == ValidationStatus.INVALID
    assert failure.is_valid is False

    committee = Committee.create_standard("Governance Validation Slice")
    deliberation = committee.deliberate(
        "Should we remediate the validator failure?",
        context=f"{failure.model_id}: {failure.issues[0]}",
        options=["remediate", "ignore"],
    )
    committee.record_decision(
        deliberation,
        decision="remediate",
        rationale="Validation failures should produce corrective action and re-verification.",
    )
    assert committee.get_decision_log()[0]["decision"] == "remediate"

    gate_review = PhaseGateReview(
        phase_number=1,
        checklist=[
            ChecklistItem("Validation failure confirmed", required=True, passed=True),
            ChecklistItem("Governance decision recorded", required=True, passed=True),
            ChecklistItem("Re-verification passed", required=True, passed=False),
        ],
        status=ProtocolStatus.IN_PROGRESS,
        reviewer="@Prime",
    )
    assert gate_review.is_passing() is False

    remediation = AutoFixResult(
        file_path=model_path,
        fix_type=FixType.FRONTMATTER,
        success=True,
        before="invalid-hash",
        after="computed hash registered",
        confidence=0.95,
        requires_review=False,
        duration_ms=1.0,
    )
    assert remediation.success is True

    expected_hash = hashlib.sha256(model_path.read_bytes()).hexdigest()
    reverified = validator.validate(
        str(model_path),
        "demo-model",
        expected_hash=expected_hash,
    )
    assert reverified.status == ValidationStatus.VALID
    assert reverified.is_valid is True

    gate_review.checklist[2].check(True, notes="validator passes after remediation")
    gate_review.status = ProtocolStatus.PASSED
    assert gate_review.is_passing() is True

    workflow = WorkflowEngine("Governance Validation Slice")
    with workflow.phase(WorkflowPhase.OBSERVE) as ctx:
        ctx.record("failure", failure.to_dict())
    with workflow.phase(WorkflowPhase.THINK) as ctx:
        ctx.record("decision", deliberation.decision)
    with workflow.phase(WorkflowPhase.PLAN) as ctx:
        ctx.add_workstream("ws-remediate", "Apply remediation", owner="@Forge")
    with workflow.phase(WorkflowPhase.EXECUTE) as ctx:
        ctx.record("remediation", remediation.to_dict())
    with workflow.phase(WorkflowPhase.VERIFY) as ctx:
        ctx.record("reverified", reverified.to_dict())
    with workflow.phase(WorkflowPhase.LEARN) as ctx:
        ctx.record(
            "principle", "validator failures must route through governance and re-verification"
        )

    workflow_gate = GateReview(
        phase_name="verify",
        test_count=1,
        test_baseline=0,
        ruff_errors=0,
        notes=["governance validation slice"],
    )
    assert workflow_gate.check_gate(min_tests_added=0, max_ruff_errors=0) is True
    workflow.add_gate_review(workflow_gate)
    workflow.add_retrospective(
        Retrospective(
            phase_name="learn",
            what_went_well=["closed validator -> governance -> remediation -> verify loop"],
            principles_extracted=["re-verify after remediation"],
        )
    )

    summary = workflow.get_summary()
    assert summary["phases_completed"] == ["observe", "think", "plan", "execute", "verify", "learn"]
    assert summary["gate_reviews"] == 1
    assert summary["retrospectives"] == 1
