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

from __future__ import annotations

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
    )
