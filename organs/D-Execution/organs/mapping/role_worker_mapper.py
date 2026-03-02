from threading import Lock
from typing import Dict, Optional, List
from datetime import datetime
from dataclasses import dataclass
import logging

from worker_registry import WorkerRegistry
from worker_abstraction import WorkerStatus
from role_manager import RoleManager
from binding_strategies import BindingStrategy

# Configure logging
logger = logging.getLogger(__name__)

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
    state_snapshot: Optional[Dict] = None

class RoleWorkerMapper:
    """角色-Worker 映射器"""
    
    def __init__(self, 
                 role_manager: RoleManager,
                 worker_registry: WorkerRegistry,
                 strategy: BindingStrategy):
        self.role_manager = role_manager
        self.worker_registry = worker_registry
        self.strategy = strategy
        self._sessions: Dict[str, RoleWorkerSession] = {}
        self._lock = Lock()
    
    def assume_role(self, role_id: str, context: Optional[Dict] = None) -> str:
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
            
            # 4. Create session
            session_id = self._generate_session_id(role_id, worker.worker_id)
            session = RoleWorkerSession(
                session_id=session_id,
                role_id=role_id,
                worker_id=worker.worker_id,
                started_at=datetime.now(),
                last_active=datetime.now()
            )
            self._sessions[session_id] = session
            
            # 5. Update worker status (simplified)
            # In a real implementation, worker might handle multiple sessions
            if worker.status == WorkerStatus.IDLE:
                worker.status = WorkerStatus.BUSY
            
            # 6. Update role state
            try:
                self.role_manager.update_role(role_id, {
                    'state': {
                        'current_task': context.get('task_id') if context else None,
                        'active_worker': worker.worker_id,
                        'status': 'active',
                        'last_active': datetime.now().isoformat(),
                        'session_count': role_profile.state.session_count + 1
                    }
                })
            except Exception as e:
                logger.error(f"Failed to update role state: {e}")
            
            logger.info(f"Role {role_id} assumed by worker {worker.worker_id} (Session: {session_id})")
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
            
            # 2. Get worker
            worker = self.worker_registry.get_worker(session.worker_id)
            if worker:
                # Update worker status if needed (simplified)
                # Ideally we check if it has other sessions
                worker.status = WorkerStatus.IDLE
            
            # 3. Update role state
            try:
                role_profile = self.role_manager.get_role(session.role_id)
                if role_profile:
                    self.role_manager.update_role(session.role_id, {
                        'state': {
                            'current_task': None,
                            'active_worker': None,
                            'status': 'idle',
                            'last_active': datetime.now().isoformat(),
                            'session_count': role_profile.state.session_count
                        }
                    })
            except Exception as e:
                logger.error(f"Failed to update role state on release: {e}")

            # 4. Clear session
            del self._sessions[session_id]
            logger.info(f"Session {session_id} released")
            return True

    def _generate_session_id(self, role_id: str, worker_id: str) -> str:
        """Generate session ID"""
        import hashlib
        import time
        data = f"{role_id}-{worker_id}-{time.time()}"
        return hashlib.sha256(data.encode()).hexdigest()[:16]
