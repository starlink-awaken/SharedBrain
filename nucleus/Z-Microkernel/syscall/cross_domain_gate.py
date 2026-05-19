from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Cross Domain Gate ≡ Module
# 内涵 ≝ {Cross, Domain, Gate}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, CrossDomainGate)}
# 功能 ⊢ {Cross_Domain, Domain_Gate, Gate_Init}
# =============================================================================

# ---
# domain: nucleus
# layer: microkernel
# status: active
# ---

"""
Cross-domain and worker-spawn policy gate.

Lightweight wrapper around RolePolicyGate that maps cross-domain calls and
worker spawn requests into resource/action pairs, evaluates them, and logs
every decision via DurableMessageBridge for audit trail.
"""

import logging
from typing import TypedDict, cast

from nucleus.Z_Microkernel.syscall.durable_message_bridge import DurableMessageBridge
from nucleus.Z_Microkernel.syscall.role_policy_gate import RolePolicyDecision, RolePolicyGate
from nucleus.Z_Spore.interfaces.contracts import RoleBindingStateRecord, RolePolicyRecord

logger = logging.getLogger(__name__)


class CrossDomainAuditDetail(TypedDict):
    source_domain: str
    target_domain: str
    action: str
    resource: str


class WorkerSpawnAuditDetail(TypedDict):
    parent_task_id: str
    worker_type: str
    resource: str
    action: str


class AuditRecord(TypedDict, total=False):
    kind: str
    source_domain: str
    target_domain: str
    parent_task_id: str
    worker_type: str
    resource: str
    action: str
    allowed: bool
    effect: str
    reason: str
    requires_approval: bool


class CrossDomainGate:
    """Policy gate for cross-domain calls and worker spawn requests.

    Delegates evaluation to RolePolicyGate and records every decision
    through DurableMessageBridge for a complete audit trail.
    """

    AUDIT_TOPIC = "cross_domain_gate.audit"

    def __init__(
        self,
        *,
        gate: RolePolicyGate | None = None,
        bridge: DurableMessageBridge | None = None,
        policies: list[RolePolicyRecord] | None = None,
    ) -> None:
        self._gate = gate or RolePolicyGate()
        self._bridge = bridge or DurableMessageBridge()
        self._policies: list[RolePolicyRecord] = policies or []

    def evaluate_cross_domain(
        self,
        source_domain: str,
        target_domain: str,
        action: str,
        role_state: RoleBindingStateRecord | None = None,
    ) -> RolePolicyDecision:
        """Evaluate a cross-domain call from *source_domain* to *target_domain*."""
        resource = f"bos://{target_domain}"
        decision = self._gate.evaluate(
            role_state,
            self._policies,
            resource=resource,
            action=action,
        )
        self._record_audit(
            kind="cross_domain",
            detail={
                "source_domain": source_domain,
                "target_domain": target_domain,
                "action": action,
                "resource": resource,
            },
            decision=decision,
        )
        logger.info(
            "Cross-domain %s→%s action=%s allowed=%s",
            source_domain,
            target_domain,
            action,
            decision.allowed,
        )
        return decision

    def evaluate_worker_spawn(
        self,
        parent_task_id: str,
        worker_type: str,
        role_state: RoleBindingStateRecord | None = None,
    ) -> RolePolicyDecision:
        """Evaluate a worker spawn request."""
        resource = f"bos://workers/{worker_type}"
        action = "spawn"
        decision = self._gate.evaluate(
            role_state,
            self._policies,
            resource=resource,
            action=action,
        )
        self._record_audit(
            kind="worker_spawn",
            detail={
                "parent_task_id": parent_task_id,
                "worker_type": worker_type,
                "resource": resource,
                "action": action,
            },
            decision=decision,
        )
        logger.info(
            "Worker spawn parent=%s type=%s allowed=%s",
            parent_task_id,
            worker_type,
            decision.allowed,
        )
        return decision

    def _record_audit(
        self,
        *,
        kind: str,
        detail: CrossDomainAuditDetail | WorkerSpawnAuditDetail,
        decision: RolePolicyDecision,
    ) -> None:
        payload = cast(
            AuditRecord,
            {
                "kind": kind,
                **detail,
                "allowed": decision.allowed,
                "effect": decision.effect,
                "reason": decision.reason,
                "requires_approval": decision.requires_approval,
            },
        )
        self._bridge.event_store.publish(
            self.AUDIT_TOPIC,
            payload=dict(payload),
            publisher="cross_domain_gate",
            subscribers=[],
        )


__all__ = ["CrossDomainGate"]
