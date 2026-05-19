from __future__ import annotations

"""
---
Type: Interface
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: nucleus/interfaces
Summary: "Collective orchestration contract - normalized orchestration envelope for governed worker execution."
Authority: docs/20-architecture/protocols/collective-orchestration-contract.md
Tags:
  - orchestration
  - collective
  - runtime
  - governance
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Collective Orchestration ≡ Module
# 内涵 ≝ {Collective, Orchestration}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, CollectiveOrchestration)}
# 功能 ⊢ {Collective_Orchestration, Init_Collective, Validate_Orchestration}
# =============================================================================



from dataclasses import asdict, dataclass, field
from typing import Any
from uuid import uuid4

from nucleus.interfaces.worker_context import WorkerContext


@dataclass
class CollectiveOrchestrationEnvelope:
    """Normalized orchestration envelope for collective runtime workers."""

    orchestration_id: str
    worker_id: str
    role_id: str
    task_id: str
    goal: str
    target: str
    control_plane: str = ""
    controller_session_id: str = ""
    controller_node_id: str = ""
    governance: dict[str, Any] = field(default_factory=dict)
    resources: dict[str, Any] = field(default_factory=dict)
    input_payload: dict[str, Any] = field(default_factory=dict)
    orchestration_status: str = "pending"
    checkpoint_id: str = ""
    resume_from_checkpoint: str = ""
    interruption: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON-serialisable mapping."""
        return asdict(self)


def orchestration_from_worker_context(
    ctx: WorkerContext,
    *,
    goal: str,
    target: str = "",
    input_payload: dict[str, Any] | None = None,
    orchestration_id: str | None = None,
    status: str = "pending",
    checkpoint_id: str = "",
    resume_from_checkpoint: str = "",
    interruption: dict[str, Any] | None = None,
) -> CollectiveOrchestrationEnvelope:
    """Build a collective orchestration envelope from a WorkerContext."""
    return CollectiveOrchestrationEnvelope(
        orchestration_id=orchestration_id or f"orch-{uuid4().hex[:10]}",
        worker_id=ctx.worker_id,
        role_id=ctx.role_id,
        task_id=ctx.task_id,
        goal=goal,
        target=target or ctx.role_id,
        control_plane=ctx.control_plane,
        controller_session_id=ctx.controller_session_id,
        controller_node_id=ctx.controller_node_id,
        governance={
            "owner_id": ctx.owner_id,
            "parent_node_id": ctx.parent_node_id,
            "run_mode": ctx.run_mode,
            "risk_tier": ctx.risk_tier,
            "governance_scope": ctx.governance_scope,
        },
        resources={
            "tool_permissions": list(ctx.tool_permissions),
            "memory_mounts": list(ctx.memory_mounts),
        },
        input_payload=input_payload or {},
        orchestration_status=status,
        checkpoint_id=checkpoint_id,
        resume_from_checkpoint=resume_from_checkpoint,
        interruption=dict(interruption or {}),
    )


def orchestration_with_status(
    envelope: CollectiveOrchestrationEnvelope,
    *,
    status: str,
    checkpoint_id: str = "",
    interruption_reason: str = "",
) -> CollectiveOrchestrationEnvelope:
    """Return an updated envelope carrying checkpoint/resume/interruption semantics."""
    payload = envelope.to_dict()
    payload["orchestration_status"] = status
    if checkpoint_id:
        payload["checkpoint_id"] = checkpoint_id
    if status == "resumed" and checkpoint_id:
        payload["resume_from_checkpoint"] = checkpoint_id
    if interruption_reason:
        payload["interruption"] = {"reason": interruption_reason}
    return CollectiveOrchestrationEnvelope(**payload)
