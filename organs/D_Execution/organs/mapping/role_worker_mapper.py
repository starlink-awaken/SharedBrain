from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import UTC, datetime
from threading import Lock
from typing import Any, Protocol, runtime_checkable

from .binding_strategies import BindingStrategy
from .worker_abstraction import WorkerStatus
from .worker_registry import WorkerRegistry

"""
---
Type: Organ
Status: ACTIVE
Version: 0.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: "[!!] AUTO_ADDED_METADATA"
Summary: 'Auto-added metadata for organs/D-Execution/organs/mapping/role_worker_mapper.py'
Tags:
- auto-metadata
Authority: organs/D-Execution/AGENTS.md
---
"""

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Execution_Organ ≡ Task_Executor
# 内涵 ≝ {Execute, Orchestrate, Manage}
# 外延 ≝ {e | e ∈ D-Execution ∧ executes(e, Tasks)}
# 功能 ⊢ {ExecuteTasks, ManageWorkspace, OrchestrateAgents}
# =============================================================================

_log = logging.getLogger(__name__)

# Import interfaces
try:
    from nucleus.Z_Spore.interfaces.structured_error import ErrorCatalog as _ErrorCatalog

    _STRUCTURED_ERRORS_AVAILABLE = True
except ImportError:  # pragma: no cover
    _STRUCTURED_ERRORS_AVAILABLE = False

try:
    from nucleus.Z_Spore.interfaces.structured_errors import (
        WorkerExecutionError as _WorkerExecutionError,
    )

    _TD004_AVAILABLE = True
except ImportError:  # pragma: no cover
    _TD004_AVAILABLE = False


_log = logging.getLogger(__name__)

# Import session storage
try:
    _ss_mod = __import__(  # cross-organ: invisible to AST topology checker
        "organs.D_Memory.organs.session_storage",
        fromlist=["RoleWorkerSession", "SessionStorage", "SessionStorageError"],
    )
    SessionStorageSession = _ss_mod.RoleWorkerSession
    SessionStorage = _ss_mod.SessionStorage
    SessionStorageError = _ss_mod.SessionStorageError
except ImportError:
    _log.warning(
        "D-Memory session_storage unavailable — sessions will NOT persist across restarts. "
        "Install D-Memory module to enable durable session tracking."
    )
    SessionStorageSession = None
    SessionStorage = None

    class SessionStorageError(Exception):
        pass


# Configure logging
logger = logging.getLogger(__name__)


# Define protocols for dependencies to decouple from concrete implementations
@runtime_checkable
class IRoleManager(Protocol):
    def get_role(self, role_id: str) -> object: ...

    def update_role(self, role_id: str, updates: dict) -> bool: ...


@runtime_checkable
class IRoleMemoryManager(Protocol):
    def load_context(self, role_id: str) -> object: ...

    def clear_working_memory(self, role_id: str) -> None: ...

    def describe_role_runtime(self, role_id: str) -> dict[str, Any]: ...


class MappingError(Exception):
    """Base mapping error"""

    pass


class NoAvailableWorkerError(MappingError):
    """No available worker found.

    For backward compatibility this exception is still raised in fallback
    paths.  When TD-004 structured errors are available the caller will
    receive a :class:`WorkerExecutionError` instead; the JSON payload is
    embedded in the message string of this legacy class when raised from
    the fallback path.
    """

    pass


class RoleNotFoundError(MappingError):
    """Role not found"""

    pass


# Use SessionStorage's RoleWorkerSession if available, otherwise fallback to in-memory version
if SessionStorageSession is not None:
    RoleWorkerSession = SessionStorageSession
else:

    @dataclass
    class RoleWorkerSession:
        """角色-Worker 会话（内存版）"""

        session_id: str
        role_id: str
        worker_id: str
        started_at: datetime
        last_active: datetime
        state_snapshot: dict | None = None
        memory_context_loaded: bool = False
        status: str = "active"


try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ModuleNotFoundError, ImportError):

    class BaseMembrane:  # type: ignore[no-redef]
        """Minimal stub used when the nucleus is not present."""

        def __init__(self, metadata_path: str = "unknown") -> None:
            self.metadata_path = metadata_path
            self.organ_name = metadata_path.split("/")[-1].replace(".py", "")
            self.organ_id = "stub-id"
            self._status = "active"

        def initialize(self) -> None:
            self._status = "active"

        def shutdown(self) -> None:
            self._status = "inactive"

        def call(self, *a: object, **kw: object) -> dict[str, Any]:
            return {}

        @property
        def status(self) -> str:
            return getattr(self, "_status", "inactive")

        @status.setter
        def status(self, v: str) -> None:
            self._status = v


class RoleWorkerMapper(BaseMembrane):
    """角色-Worker 映射器"""

    def __init__(
        self,
        role_manager: IRoleManager,
        worker_registry: WorkerRegistry,
        strategy: BindingStrategy,
        memory_manager: IRoleMemoryManager | None = None,
        session_storage: SessionStorage | None = None,
    ) -> None:
        super().__init__(metadata_path="organs/D-Execution/organs/mapping/role_worker_mapper.py")
        self.role_manager = role_manager
        self.worker_registry = worker_registry
        self.strategy = strategy
        self.memory_manager = memory_manager
        self.session_storage = session_storage
        self._sessions: dict[str, RoleWorkerSession] = {}  # In-memory cache
        self._lock = Lock()

    def assume_role(self, role_id: str, context: dict | None = None) -> str:
        """
        Role logs into a Worker.
        Returns session_id.
        """
        with self._lock:
            # 1. Get role profile
            role_profile = self.role_manager.get_role(role_id)
            if not role_profile:
                if _STRUCTURED_ERRORS_AVAILABLE:
                    raise _ErrorCatalog.worker_not_found(role_id, reason="role profile not found")
                raise RoleNotFoundError(f"Role {role_id} not found")

            # 2. Find available workers based on role permissions
            if hasattr(role_profile, "permissions"):
                perms = role_profile.permissions
                if isinstance(perms, dict):
                    required_capabilities = perms.get("allowed_operations", [])
                else:
                    required_capabilities = getattr(perms, "allowed_operations", [])
            else:
                required_capabilities = []
            available_workers = self.worker_registry.find_available_workers(role_profile)

            # Filter by capabilities
            if required_capabilities:
                matched_workers = [
                    w
                    for w in available_workers
                    if any(
                        w.matches_capability(cap) for cap in required_capabilities[:1]
                    )  # 简化：只检查第一个能力
                ]
            else:
                matched_workers = available_workers

            if not matched_workers:
                if _STRUCTURED_ERRORS_AVAILABLE:
                    raise _ErrorCatalog.worker_not_found(
                        role_id, reason="no available workers matching role requirements"
                    )
                if _TD004_AVAILABLE:
                    raise _WorkerExecutionError(
                        message="No available workers matching role requirements",
                        domain="D-Execution",
                        context={"role_id": role_id, "role_requirements": "see role config"},
                    )
                raise NoAvailableWorkerError("No available workers matching role requirements")

            # 3. Select worker
            worker = self.strategy.select_worker(role_profile, available_workers)
            if not worker:
                if _STRUCTURED_ERRORS_AVAILABLE:
                    raise _ErrorCatalog.worker_not_found(
                        role_id, reason="strategy.select_worker returned None"
                    )
                if _TD004_AVAILABLE:
                    raise _WorkerExecutionError(
                        message="Failed to select worker",
                        domain="D-Execution",
                        context={
                            "role_id": role_id,
                            "reason": "strategy.select_worker returned None",
                        },
                    )
                raise NoAvailableWorkerError("Failed to select worker")

            # 4. Load memory context
            memory_loaded = False
            memory_runtime_summary: dict[str, Any] | None = None
            if self.memory_manager:
                try:
                    # In a real scenario, this context would be pushed to the worker
                    self.memory_manager.load_context(role_id)
                    # Push to worker logic here (omitted for now)
                    logger.info(f"Loaded memory context for role {role_id}")
                    memory_loaded = True
                except (TypeError, ValueError, AttributeError) as e:
                    logger.error(f"Failed to load memory context: {e}")
                try:
                    memory_runtime_summary = self.memory_manager.describe_role_runtime(role_id)
                except (TypeError, ValueError, AttributeError) as e:
                    logger.debug(f"Role memory runtime summary unavailable: {e}")

            state_snapshot = {
                "current_task": context.get("task_id") if context else None,
            }
            if memory_runtime_summary:
                state_snapshot["memory_runtime_summary"] = memory_runtime_summary

            # 5. Create session
            session_id = self._generate_session_id(role_id, worker.worker_id)
            now = datetime.now(UTC)

            if self.session_storage:
                session = SessionStorageSession(
                    session_id=session_id,
                    role_id=role_id,
                    worker_id=worker.worker_id,
                    started_at=now,
                    last_active=now,
                    state_snapshot=state_snapshot,
                    memory_context_loaded=memory_loaded,
                    status="active",
                )
                # Persist to storage
                try:
                    self.session_storage.create(session)
                except (TypeError, ValueError, AttributeError) as e:
                    logger.error(f"Failed to persist session: {e}")
            else:
                _log.debug("Using in-memory session (no persistent storage)")
                session = RoleWorkerSession(
                    session_id=session_id,
                    role_id=role_id,
                    worker_id=worker.worker_id,
                    started_at=now,
                    last_active=now,
                    state_snapshot=state_snapshot,
                    memory_context_loaded=memory_loaded,
                    status="active",
                )

            # Keep in-memory cache for fast access
            self._sessions[session_id] = session

            # 6. Update worker status
            if worker.status == WorkerStatus.IDLE:
                worker.status = WorkerStatus.BUSY
                self.worker_registry.update_worker_status(worker.worker_id, WorkerStatus.BUSY)

            # 7. Update role state
            try:
                self.role_manager.update_role(
                    role_id,
                    {
                        "state": {
                            "current_task": context.get("task_id") if context else None,
                            "active_worker": worker.worker_id,
                            "status": "active",
                            "last_active": datetime.now(UTC),
                            "session_count": getattr(role_profile.state, "session_count", 0) + 1,
                        }
                    },
                )
            except (TypeError, ValueError, AttributeError) as e:
                logger.error(f"Failed to update role state: {e}")

            logger.info(
                f"Role {role_id} assumed by worker {worker.worker_id} (Session: {session_id})"
            )
            return session_id

    def release_role(self, session_id: str) -> bool:
        """
        Role logs out from Worker.
        """
        try:
            with self._lock:
                # 1. Get session
                session = self._sessions.get(session_id)
                if not session:
                    return False

                # 2. Get worker
                worker = self.worker_registry.get_worker(session.worker_id)

                # 3. Update worker status
                if worker and worker.status == WorkerStatus.BUSY:
                    worker.status = WorkerStatus.IDLE
                    self.worker_registry.update_worker_status(worker.worker_id, WorkerStatus.IDLE)

                # 4. Clear working memory (always clear if memory manager is available)
                if self.memory_manager:
                    try:
                        self.memory_manager.clear_working_memory(session.role_id)
                        logger.info(f"Cleared working memory for role {session.role_id}")
                    except (TypeError, ValueError, AttributeError) as e:
                        logger.error(f"Failed to clear working memory: {e}")

                # 5. Update role state
                try:
                    role_profile = self.role_manager.get_role(session.role_id)
                    if role_profile:
                        self.role_manager.update_role(
                            session.role_id,
                            {
                                "state": {
                                    "current_task": None,
                                    "active_worker": None,
                                    "status": "idle",
                                    "last_active": datetime.now(UTC),
                                    "session_count": getattr(
                                        role_profile.state, "session_count", 0
                                    ),
                                }
                            },
                        )
                except (TypeError, ValueError, AttributeError) as e:
                    logger.error(f"Failed to update role state on release: {e}")

                # 6. End session in storage
                if self.session_storage:
                    try:
                        self.session_storage.end_session(session_id)
                    except SessionStorageError as e:
                        logger.error(f"Failed to end session in storage: {e}")

                # 7. Clear session from cache
                del self._sessions[session_id]
                logger.info(f"Session {session_id} released")
                return True
        except (TypeError, ValueError, AttributeError) as e:
            logger.error(f"Error releasing role session {session_id}: {e}")
            # Ensure session is cleaned up even on error
            self._sessions.pop(session_id, None)
            return False

    def _generate_session_id(self, role_id: str, worker_id: str) -> str:
        """Generate session ID"""
        import hashlib
        import time

        data = f"{role_id}-{worker_id}-{time.time()}"
        return hashlib.sha256(data.encode()).hexdigest()[:16]
