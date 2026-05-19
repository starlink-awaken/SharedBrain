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
# Test Governance Observability Bridge ≡ Test
# 内涵 ≝ {Test, Governance, Observability, Bridge}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestGovernanceObservabilityBridge)}
# 功能 ⊢ {Test_Governance, Governance_Observability, Observability_Init}
# =============================================================================

# ---
# domain: nucleus
# layer: test
# status: active
# ---

import hashlib
import sqlite3

from organs.D_Execution.organs.engine.event_bus import EventBus, make_event
from organs.D_Execution.organs.model_validator import ModelValidator, ValidationStatus
from organs.D_Governance.organs.governance_observability_bridge import (
    GovernanceObservabilityBridge,
)
from organs.D_Immunity.organs.audit_ledger import AuditLedger


def test_governance_observability_bridge_escalates_validation_failure(
    monkeypatch,
    tmp_path,
) -> None:
    monkeypatch.setenv("BOS_ROOT", str(tmp_path))

    model_path = tmp_path / "model.bin"
    model_path.write_text("governance-bridge", encoding="utf-8")

    validator = ModelValidator(mode="strict")
    failure = validator.validate(
        str(model_path),
        "bridge-model",
        expected_hash="invalid-hash",
    )
    assert failure.status == ValidationStatus.INVALID

    expected_hash = hashlib.sha256(model_path.read_bytes()).hexdigest()
    reverified = validator.validate(
        str(model_path),
        "bridge-model",
        expected_hash=expected_hash,
    )
    assert reverified.status == ValidationStatus.VALID

    audit_ledger = AuditLedger()
    event_bus = EventBus.get_instance()
    listener_id = event_bus.add_listener()

    def publish(topic: str, payload: dict[str, object]) -> None:
        event_bus.publish(make_event(topic, "governance_observability_bridge", payload))

    bridge = GovernanceObservabilityBridge(
        audit_logger=audit_ledger,
        event_publisher=publish,
    )
    escalation = bridge.escalate_validation_failure(
        failure,
        actor="@Bridge",
        trace_id="trace-bridge-001",
        remediation={"strategy": "register correct hash"},
        reverified_result=reverified,
    )

    assert escalation.decision == "remediate"
    assert escalation.audit_logged is True
    assert escalation.gate_review.is_passing() is True
    assert escalation.workflow.get_summary()["phases_completed"] == [
        "observe",
        "think",
        "plan",
        "execute",
        "verify",
        "learn",
    ]

    events = event_bus.get_events(listener_id)
    assert events
    assert events[-1].event_type == bridge.EVENT_TOPIC
    assert events[-1].payload["model_id"] == "bridge-model"
    assert events[-1].payload["gate_review_passed"] is True

    with sqlite3.connect(audit_ledger.db_path) as conn:
        row = conn.execute(
            """
            SELECT actor, action, resource, result
            FROM audit_log
            ORDER BY id DESC
            LIMIT 1
            """
        ).fetchone()
    assert row == (
        "@Bridge",
        "governance.validation_escalation",
        "bridge-model",
        "REMEDIATE",
    )
