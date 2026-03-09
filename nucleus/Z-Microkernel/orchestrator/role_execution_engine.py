"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Architect'
Layer: Z-Microkernel
Constraint: "[!!] ROLE_SYNAPSE_BRIDGE"
Summary: "RoleExecutionEngine — bridges Role system to ISynapseWorker execution layer"
Tags:
- role
- synapse
- execution
- bridge
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Role Execution Engine ≡ Engine
# 内涵 ≝ {Role, Execution, Engine}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, RoleExecutionEngine)}
# 功能 ⊢ {Role_Execution, Execution_Engine, Engine_Init}
# =============================================================================

# 🎭 Role Execution Engine
# 职责: 连接 IRole 系统到 SynapseRouter 执行层。
# 提供 Role→Synapse 路由桥梁、上下文合成、会话管理和 EU 追踪。


import logging
import os
import sys
import time
import uuid
from dataclasses import dataclass, field
from typing import Any

_log = logging.getLogger(__name__)

# Path injection for Z-Microkernel context
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))

try:
    from nucleus.interfaces.synapse import MessageEnvelope  # noqa: F401
except ImportError:
    from synapse import MessageEnvelope  # type: ignore[no-redef]  # noqa: F401

try:
    from synapse_registry import get_synapse_registry
except ImportError:
    get_synapse_registry = None  # type: ignore[assignment]

try:
    from synapse_router import get_synapse_router
except ImportError:
    get_synapse_router = None  # type: ignore[assignment]


@dataclass
class RoleSession:
    """Active session for a Role interacting with the system."""

    session_id: str = field(default_factory=lambda: f"sess-{uuid.uuid4().hex[:8]}")
    role_id: str = ""
    eu_budget: float = 100.0
    eu_consumed: float = 0.0
    context: dict[str, Any] = field(default_factory=dict)
    created_at: float = field(default_factory=time.time)
    last_active: float = field(default_factory=time.time)

    @property
    def eu_remaining(self) -> float:
        return max(0.0, self.eu_budget - self.eu_consumed)

    def charge(self, amount: float) -> bool:
        if self.eu_consumed + amount > self.eu_budget:
            return False
        self.eu_consumed += amount
        self.last_active = time.time()
        return True


@dataclass
class ExecutionResult:
    """Result of a role task execution."""

    session_id: str
    envelope_id: str
    status: str  # "success" | "rejected" | "error" | "no_synapse"
    output: Any = None
    error: str = ""
    eu_used: float = 0.0
    synapse_id: str = ""
    duration_ms: float = 0.0


class RoleExecutionEngine:
    """Bridges the Role system to the ISynapseWorker execution layer.

    Responsibilities:
    - Context synthesis: persona + memory snapshot + permissions → MessageEnvelope
    - Session management: EU budget tracking per active role session
    - Route role tasks to the best available Synapse via SynapseRouter
    - Return structured ExecutionResult with EU accounting
    """

    def __init__(self):
        self._sessions: dict[str, RoleSession] = {}
        self._default_eu_cost = 1.0  # EU per task

    # ── Session lifecycle ──────────────────────────────────────────────────

    def create_session(self, role_id: str, eu_budget: float = 100.0) -> RoleSession:
        """Create a new execution session for a role."""
        session = RoleSession(role_id=role_id, eu_budget=eu_budget)
        self._sessions[session.session_id] = session
        _log.info("RoleSession created: %s (role=%s, eu=%s)", session.session_id, role_id, eu_budget)
        return session

    def get_session(self, session_id: str) -> RoleSession | None:
        return self._sessions.get(session_id)

    def close_session(self, session_id: str) -> dict[str, Any]:
        """Close session and return consumption summary."""
        session = self._sessions.pop(session_id, None)
        if not session:
            return {"error": f"Session {session_id} not found"}
        return {
            "session_id": session_id,
            "role_id": session.role_id,
            "eu_consumed": session.eu_consumed,
            "eu_budget": session.eu_budget,
            "duration_s": time.time() - session.created_at,
        }

    # ── Task execution ────────────────────────────────────────────────────

    def execute_task(
        self,
        session_id: str,
        task: str,
        required_capabilities: list[str] | None = None,
        payload: dict[str, Any] | None = None,
        eu_cost: float | None = None,
    ) -> ExecutionResult:
        """Execute a task for a role session via SynapseRouter.

        Args:
            session_id: Active RoleSession ID.
            task: Natural-language task description or method name.
            required_capabilities: Optional capability filter for routing.
            payload: Additional payload data.
            eu_cost: EU to charge for this task (default: self._default_eu_cost).

        Returns:
            ExecutionResult with status and output.
        """
        session = self._sessions.get(session_id)
        if not session:
            return ExecutionResult(
                session_id=session_id, envelope_id="", status="error",
                error=f"Session {session_id} not found"
            )

        cost = eu_cost if eu_cost is not None else self._default_eu_cost
        if not session.charge(cost):
            return ExecutionResult(
                session_id=session_id, envelope_id="", status="rejected",
                error=f"Insufficient EU: need {cost}, remaining {session.eu_remaining}"
            )

        envelope = self._build_envelope(session, task, required_capabilities, payload, cost)
        t0 = time.time()
        result = self._dispatch(session, envelope)
        result.duration_ms = (time.time() - t0) * 1000
        return result

    def _build_envelope(
        self,
        session: RoleSession,
        task: str,
        required_capabilities: list[str] | None,
        payload: dict[str, Any] | None,
        eu_budget: float,
    ) -> MessageEnvelope:
        """Build a MessageEnvelope with role context."""
        return MessageEnvelope(
            source=session.role_id,
            target="",  # SynapseRouter will select best target
            type="COMMAND",
            payload={
                "task": task,
                "required_capabilities": required_capabilities or [],
                "context": dict(session.context),
                **(payload or {}),
            },
            eu_budget=eu_budget,
        )

    def _dispatch(self, session: RoleSession, envelope: MessageEnvelope) -> ExecutionResult:
        """Route envelope through SynapseRouter."""
        base = ExecutionResult(
            session_id=session.session_id,
            envelope_id=envelope.id,
            status="no_synapse",
            eu_used=envelope.eu_budget,
        )

        if get_synapse_router is None:
            base.error = "SynapseRouter not available"
            return base

        try:
            router = get_synapse_router()
            success, output = router.route(envelope)
            base.status = "success" if success else "error"
            if success:
                base.output = output
            else:
                base.error = str(output)
        except Exception as exc:  # noqa: BLE001
            base.status = "error"
            base.error = str(exc)
            _log.warning("RoleExecutionEngine dispatch error: %s", exc)

        return base

    # ── Introspection ─────────────────────────────────────────────────────

    def list_sessions(self) -> list[dict[str, Any]]:
        return [
            {
                "session_id": s.session_id,
                "role_id": s.role_id,
                "eu_remaining": s.eu_remaining,
                "eu_consumed": s.eu_consumed,
                "age_s": time.time() - s.created_at,
            }
            for s in self._sessions.values()
        ]

    def available_synapses(self) -> list[dict[str, Any]]:
        """List registered Synapses from SynapseRegistry."""
        if get_synapse_registry is None:
            return []
        try:
            registry = get_synapse_registry()
            return registry.list_all()
        except Exception:  # noqa: BLE001
            return []


# ── SimpleRoleExecutor facade ──────────────────────────────────────────────

class SimpleRoleExecutor:
    """Simplified facade for common role execution patterns.

    Usage:
        executor = SimpleRoleExecutor()
        session_id = executor.login("developer", eu_budget=200)
        result = executor.execute(session_id, "Review this code")
        executor.logout(session_id)
    """

    def __init__(self):
        self._engine = RoleExecutionEngine()

    def login(self, role_id: str, eu_budget: float = 100.0) -> str:
        """Start a session and return session_id."""
        session = self._engine.create_session(role_id, eu_budget)
        return session.session_id

    def execute(self, session_id: str, task: str, **kwargs: Any) -> ExecutionResult:
        """Execute a task. kwargs forwarded to execute_task."""
        return self._engine.execute_task(session_id, task, **kwargs)

    def logout(self, session_id: str) -> dict[str, Any]:
        """End session and return summary."""
        return self._engine.close_session(session_id)

    def status(self) -> dict[str, Any]:
        return {
            "active_sessions": len(self._engine.list_sessions()),
            "available_synapses": len(self._engine.available_synapses()),
        }


# ── Module-level singleton ─────────────────────────────────────────────────

_engine_instance: RoleExecutionEngine | None = None


def get_role_execution_engine() -> RoleExecutionEngine:
    """Return the global RoleExecutionEngine singleton."""
    global _engine_instance
    if _engine_instance is None:
        _engine_instance = RoleExecutionEngine()
    return _engine_instance
