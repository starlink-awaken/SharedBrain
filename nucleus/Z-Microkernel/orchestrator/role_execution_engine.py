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
import importlib
import logging
import sqlite3
import threading
import time
import uuid
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any, Protocol, TypedDict, cast

_log = logging.getLogger(__name__)

from nucleus.Z_Spore.interfaces.synapse import MessageEnvelope


class _SynapseRegistry(Protocol):
    def list_all(self) -> list[dict[str, Any]]: ...


class _SynapseRouter(Protocol):
    def route(self, envelope: MessageEnvelope) -> tuple[bool, Any]: ...


class SessionCloseSummary(TypedDict):
    session_id: str
    role_id: str
    eu_consumed: float
    eu_budget: float
    duration_s: float


class SessionCloseError(TypedDict):
    error: str


class SessionSnapshot(TypedDict):
    session_id: str
    role_id: str
    eu_remaining: float
    eu_consumed: float
    age_s: float


SynapseRegistryFactory = Callable[[], _SynapseRegistry]
SynapseRouterFactory = Callable[[], _SynapseRouter]


def _get_synapse_registry_factory() -> SynapseRegistryFactory:
    module = importlib.import_module("nucleus.Z_Microkernel.mesh.synapse.registry")
    return cast(SynapseRegistryFactory, module.get_synapse_registry)


def _get_synapse_router_factory() -> SynapseRouterFactory:
    module = importlib.import_module("nucleus.Z_Microkernel.mesh.synapse.router")
    return cast(SynapseRouterFactory, module.get_synapse_router)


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

    def __init__(self) -> None:
        self._sessions: dict[str, RoleSession] = {}
        self._default_eu_cost = 1.0  # EU per task
        self._lock = threading.RLock()

    # ── Session lifecycle ──────────────────────────────────────────────────

    def create_session(self, role_id: str, eu_budget: float = 100.0) -> RoleSession:
        """Create a new execution session for a role."""
        with self._lock:
            session = RoleSession(role_id=role_id, eu_budget=eu_budget)
            self._sessions[session.session_id] = session
        _log.info(
            "RoleSession created: %s (role=%s, eu=%s)", session.session_id, role_id, eu_budget
        )
        return session

    def get_session(self, session_id: str) -> RoleSession | None:
        with self._lock:
            return self._sessions.get(session_id)

    def close_session(self, session_id: str) -> SessionCloseSummary | SessionCloseError:
        """Close session and return consumption summary."""
        with self._lock:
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
                session_id=session_id,
                envelope_id="",
                status="error",
                error=f"Session {session_id} not found",
            )

        cost = eu_cost if eu_cost is not None else self._default_eu_cost
        if not session.charge(cost):
            return ExecutionResult(
                session_id=session_id,
                envelope_id="",
                status="rejected",
                error=f"Insufficient EU: need {cost}, remaining {session.eu_remaining}",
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

        try:
            router = _get_synapse_router_factory()()
            success, output = router.route(envelope)
            base.status = "success" if success else "error"
            if success:
                base.output = output
            else:
                base.error = str(output)
        except (OSError, ValueError, RuntimeError) as exc:
            base.status = "error"
            base.error = str(exc)
            _log.warning("RoleExecutionEngine dispatch error: %s", exc)

        return base

    # ── Introspection ─────────────────────────────────────────────────────

    def list_sessions(self) -> list[SessionSnapshot]:
        with self._lock:
            sessions = list(self._sessions.values())
        return [
            {
                "session_id": s.session_id,
                "role_id": s.role_id,
                "eu_remaining": s.eu_remaining,
                "eu_consumed": s.eu_consumed,
                "age_s": time.time() - s.created_at,
            }
            for s in sessions
        ]

    def available_synapses(self) -> list[dict[str, Any]]:
        """List registered Synapses from SynapseRegistry."""
        try:
            registry = _get_synapse_registry_factory()()
            return registry.list_all()
        except (OSError, ValueError, sqlite3.Error):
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

    def __init__(self) -> None:
        self._engine = RoleExecutionEngine()

    def login(self, role_id: str, eu_budget: float = 100.0) -> str:
        """Start a session and return session_id."""
        session = self._engine.create_session(role_id, eu_budget)
        return session.session_id

    def execute(self, session_id: str, task: str, **kwargs: Any) -> ExecutionResult:
        """Execute a task. kwargs forwarded to execute_task."""
        return self._engine.execute_task(session_id, task, **kwargs)

    def logout(self, session_id: str) -> SessionCloseSummary | SessionCloseError:
        """End session and return summary."""
        return self._engine.close_session(session_id)

    def status(self) -> dict[str, Any]:
        return {
            "active_sessions": len(self._engine.list_sessions()),
            "available_synapses": len(self._engine.available_synapses()),
        }


# ── Module-level singleton managed by DI ────────────────────────────────────


def get_role_execution_engine() -> RoleExecutionEngine:
    """Return the global RoleExecutionEngine singleton via DI container."""
    # Lazy import to avoid circular dependency
    from nucleus.Z_Microkernel.infrastructure.di_container import (
        register_singleton_service,
        resolve_service,
    )

    try:
        return cast(RoleExecutionEngine, resolve_service(RoleExecutionEngine))
    except ValueError:
        # 首次调用时注册到DI容器
        engine = RoleExecutionEngine()
        register_singleton_service(RoleExecutionEngine, lambda: engine)
        _log.info("RoleExecutionEngine registered to DI container")
        return engine
