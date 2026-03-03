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

import logging
import os
import sys
from dataclasses import dataclass
from datetime import datetime
from threading import Lock
from typing import Any, Protocol, runtime_checkable

# Import interfaces
# We need to add the project root to sys.path to import from nucleus
if "BOS_ROOT" in os.environ:
    sys.path.insert(0, os.environ["BOS_ROOT"])
else:
    # Fallback to relative path
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../../../")))


from binding_strategies import BindingStrategy
from worker_abstraction import WorkerStatus
from worker_registry import WorkerRegistry

# Configure logging
logger = logging.getLogger(__name__)


# Define protocols for dependencies to decouple from concrete implementations
@runtime_checkable
class IRoleManager(Protocol):
    def get_role(self, role_id: str) -> Any: ...
    def update_role(self, role_id: str, updates: dict) -> bool: ...

@runtime_checkable
class IRoleMemoryManager(Protocol):
    def load_context(self, role_id: str) -> None: ...
    def clear_working_memory(self, role_id: str) -> None: ...


class MappingError(Exception):
    """Base mapping error"""

    pass


class NoAvailableWorkerError(MappingError):
    """No available worker found"""

    pass


class RoleNotFoundError(MappingError):
    """Role not found"""

    pass


@dataclass
class RoleWorkerSession:
    """角色-Worker 会话"""

    session_id: str
    role_id: str
    worker_id: str
    started_at: datetime
    last_active: datetime
    state_snapshot: dict | None = None
    memory_context_loaded: bool = False


class RoleWorkerMapper:
    """角色-Worker 映射器"""

    def __init__(
        self,
        role_manager: IRoleManager,
        worker_registry: WorkerRegistry,
        strategy: BindingStrategy,
        memory_manager: IRoleMemoryManager | None = None,
    ):
        self.role_manager = role_manager
        self.worker_registry = worker_registry
        self.strategy = strategy
        self.memory_manager = memory_manager
        self._sessions: dict[str, RoleWorkerSession] = {}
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
                raise RoleNotFoundError(f"Role {role_id} not found")

            # 2. Find available workers
            available_workers = self.worker_registry.find_available_workers(role_profile)
            if not available_workers:
                raise NoAvailableWorkerError("No available workers")

            # 3. Select worker
            worker = self.strategy.select_worker(role_profile, available_workers)
            if not worker:
                raise NoAvailableWorkerError("Failed to select worker")

            # 4. Load memory context
            memory_loaded = False
            if self.memory_manager:
                try:
                    # In a real scenario, this context would be pushed to the worker
                    self.memory_manager.load_context(role_id)
                    # Push to worker logic here (omitted for now)
                    logger.info(f"Loaded memory context for role {role_id}")
                    memory_loaded = True
                except Exception as e:
                    logger.error(f"Failed to load memory context: {e}")

            # 5. Create session
            session_id = self._generate_session_id(role_id, worker.worker_id)
            session = RoleWorkerSession(
                session_id=session_id,
                role_id=role_id,
                worker_id=worker.worker_id,
                started_at=datetime.now(),
                last_active=datetime.now(),
                memory_context_loaded=memory_loaded,
            )
            self._sessions[session_id] = session

            # 6. Update worker status (simplified)
            # In a real implementation, worker might handle multiple sessions
            if worker.status == WorkerStatus.IDLE:
                worker.status = WorkerStatus.BUSY

            # 7. Update role state
            try:
                self.role_manager.update_role(
                    role_id,
                    {
                        "state": {
                            "current_task": context.get("task_id") if context else None,
                            "active_worker": worker.worker_id,
                            "status": "active",
                            "last_active": datetime.now(),
                            "session_count": role_profile.state.session_count + 1,
                        }
                    },
                )
            except Exception as e:
                logger.error(f"Failed to update role state: {e}")

            logger.info(
                f"Role {role_id} assumed by worker {worker.worker_id} (Session: {session_id})"
            )
            return session_id

    def release_role(self, session_id: str) -> bool:
        """
        Role logs out from Worker.
        """
        with self._lock:
            # 1. Get session
            session = self._sessions.get(session_id)
            if not session:
                return False

            # 2. Save memory context / Clear transient
            if self.memory_manager and session.memory_context_loaded:
                try:
                    # In a real scenario, we'd pull updated state from worker
                    # Here we just clear working memory as it's transient
                    self.memory_manager.clear_working_memory(session.role_id)
                    logger.info(f"Cleared working memory for role {session.role_id}")
                except Exception as e:
                    logger.error(f"Failed to clear working memory: {e}")

            # 3. Get worker
            worker = self.worker_registry.get_worker(session.worker_id)
            if worker:
                # Update worker status if needed (simplified)
                # Ideally we check if it has other sessions
                worker.status = WorkerStatus.IDLE

            # 4. Update role state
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
                                "last_active": datetime.now(),
                                "session_count": role_profile.state.session_count,
                            }
                        },
                    )
            except Exception as e:
                logger.error(f"Failed to update role state on release: {e}")

            # 5. Clear session
            del self._sessions[session_id]
            logger.info(f"Session {session_id} released")
            return True

    def _generate_session_id(self, role_id: str, worker_id: str) -> str:
        """Generate session ID"""
        import hashlib
        import time

        data = f"{role_id}-{worker_id}-{time.time()}"
        return hashlib.sha256(data.encode()).hexdigest()[:16]
