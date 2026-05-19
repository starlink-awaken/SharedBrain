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
# Test Cross Domain Gate ≡ Test
# 内涵 ≝ {Test, Cross, Domain, Gate}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestCrossDomainGate)}
# 功能 ⊢ {Test_Cross, Cross_Domain, Domain_Init}
# =============================================================================

# ---
# domain: nucleus
# layer: test
# status: active
# ---

import pytest

from nucleus.Z_Microkernel.syscall.cross_domain_gate import CrossDomainGate
from nucleus.Z_Microkernel.syscall.durable_message_bridge import DurableMessageBridge
from nucleus.Z_Spore.interfaces.contracts import RoleBindingStateRecord, RolePolicyRecord


def _role_state(role_id: str = "worker") -> RoleBindingStateRecord:
    return {
        "role_id": role_id,
        "binding_strategy": "on_demand",
        "current_worker": None,
        "current_task_id": None,
        "session_id": None,
        "last_active": "",
        "accumulated_load": 0.0,
        "version": 1,
    }


def _allow_policy(role_id: str, resource: str, action: str) -> RolePolicyRecord:
    return {
        "role_id": role_id,
        "resource": resource,
        "action": action,
        "effect": "allow",
        "reason": "test allow",
    }


def _deny_policy(role_id: str, resource: str, action: str) -> RolePolicyRecord:
    return {
        "role_id": role_id,
        "resource": resource,
        "action": action,
        "effect": "deny",
        "reason": "test deny",
    }


@pytest.fixture()
def bridge() -> DurableMessageBridge:
    return DurableMessageBridge()


class TestCrossDomainEvaluation:
    def test_allowed_delegates_to_gate(self, bridge: DurableMessageBridge) -> None:
        policies = [_allow_policy("worker", "bos://D-Memory", "read")]
        gate = CrossDomainGate(bridge=bridge, policies=policies)
        decision = gate.evaluate_cross_domain(
            "D-Execution",
            "D-Memory",
            "read",
            role_state=_role_state(),
        )
        assert decision.allowed is True
        assert decision.effect == "allow"

    def test_denied_delegates_to_gate(self, bridge: DurableMessageBridge) -> None:
        policies = [_deny_policy("worker", "bos://D-Memory", "write")]
        gate = CrossDomainGate(bridge=bridge, policies=policies)
        decision = gate.evaluate_cross_domain(
            "D-Execution",
            "D-Memory",
            "write",
            role_state=_role_state(),
        )
        assert decision.allowed is False
        assert decision.effect == "deny"

    def test_missing_role_state_denied(self, bridge: DurableMessageBridge) -> None:
        gate = CrossDomainGate(bridge=bridge, policies=[])
        decision = gate.evaluate_cross_domain(
            "D-Execution",
            "D-Memory",
            "read",
            role_state=None,
        )
        assert decision.allowed is False


class TestWorkerSpawnEvaluation:
    def test_allowed_spawn(self, bridge: DurableMessageBridge) -> None:
        policies = [_allow_policy("worker", "bos://workers/probe", "spawn")]
        gate = CrossDomainGate(bridge=bridge, policies=policies)
        decision = gate.evaluate_worker_spawn(
            "task-001",
            "probe",
            role_state=_role_state(),
        )
        assert decision.allowed is True

    def test_denied_spawn(self, bridge: DurableMessageBridge) -> None:
        policies = [_deny_policy("worker", "bos://workers/probe", "spawn")]
        gate = CrossDomainGate(bridge=bridge, policies=policies)
        decision = gate.evaluate_worker_spawn(
            "task-001",
            "probe",
            role_state=_role_state(),
        )
        assert decision.allowed is False

    def test_missing_role_state(self, bridge: DurableMessageBridge) -> None:
        gate = CrossDomainGate(bridge=bridge, policies=[])
        decision = gate.evaluate_worker_spawn("task-001", "probe", role_state=None)
        assert decision.allowed is False


class TestAuditTrail:
    def test_cross_domain_records_audit(self, bridge: DurableMessageBridge) -> None:
        policies = [_allow_policy("worker", "bos://D-Memory", "read")]
        gate = CrossDomainGate(bridge=bridge, policies=policies)
        gate.evaluate_cross_domain(
            "D-Execution",
            "D-Memory",
            "read",
            role_state=_role_state(),
        )
        events = list(bridge.event_store.replay(CrossDomainGate.AUDIT_TOPIC))
        assert len(events) == 1
        payload = events[0].payload
        assert payload["kind"] == "cross_domain"
        assert payload["source_domain"] == "D-Execution"
        assert payload["target_domain"] == "D-Memory"
        assert payload["allowed"] is True

    def test_worker_spawn_records_audit(self, bridge: DurableMessageBridge) -> None:
        policies = [_allow_policy("worker", "bos://workers/probe", "spawn")]
        gate = CrossDomainGate(bridge=bridge, policies=policies)
        gate.evaluate_worker_spawn("task-001", "probe", role_state=_role_state())
        events = list(bridge.event_store.replay(CrossDomainGate.AUDIT_TOPIC))
        assert len(events) == 1
        payload = events[0].payload
        assert payload["kind"] == "worker_spawn"
        assert payload["parent_task_id"] == "task-001"

    def test_multiple_evaluations_accumulate(self, bridge: DurableMessageBridge) -> None:
        policies = [
            _allow_policy("worker", "bos://D-Memory", "read"),
            _allow_policy("worker", "bos://workers/probe", "spawn"),
        ]
        gate = CrossDomainGate(bridge=bridge, policies=policies)
        gate.evaluate_cross_domain("D-Exec", "D-Memory", "read", role_state=_role_state())
        gate.evaluate_worker_spawn("t1", "probe", role_state=_role_state())
        events = list(bridge.event_store.replay(CrossDomainGate.AUDIT_TOPIC))
        assert len(events) == 2
