from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any

from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

logger: Incomplete

class TransactionStatus(Enum):
    PENDING = "pending"
    PREPARING = "preparing"
    COMMITTED = "committed"
    ROLLED_BACK = "rolled_back"
    FAILED = "failed"

@dataclass
class Transaction:
    transaction_id: str
    role_id: str
    worker_id: str
    session_id: str
    status: TransactionStatus
    started_at: datetime
    completed_at: datetime | None = ...
    operations: list[dict] = field(default_factory=list)
    error: str | None = ...

class OptimisticLockError(Exception): ...
class VersionConflictError(OptimisticLockError): ...
class WorkerLockError(Exception): ...

class AtomicStateManager(BaseMembrane):
    MAX_RETRIES: int
    LOCK_TIMEOUT: float
    RETRY_DELAY_BASE: float
    role_state_storage: Incomplete
    session_storage: Incomplete
    worker_registry: Incomplete
    def __init__(
        self,
        role_state_storage: Any | None = None,
        session_storage: Any | None = None,
        worker_registry: Any | None = None,
    ) -> None: ...
    def assume_role_atomic(
        self, role_id: str, worker_id: str, task_context: dict
    ) -> tuple[bool, str | None]: ...
    def release_role_atomic(self, session_id: str) -> tuple[bool, str | None]: ...
    def check_version_conflict(self, expected_version: int, actual_version: int) -> bool: ...
    def get_transaction_history(
        self, role_id: str | None = None, limit: int = 100
    ) -> list[Transaction]: ...

def create_atomic_manager(
    use_persistent_storage: bool = False, db_path: str = ".bos_atomic_states.db"
) -> AtomicStateManager: ...

class _SQLiteRoleStateStorage(BaseMembrane):
    def __init__(self, db_path: str) -> None: ...
    def get_version(self, role_id: str) -> int: ...
    def save(self, state: dict) -> bool: ...
    def atomic_save(self, role_id: str, state: dict, expected_version: int): ...

class _SQLiteAtomicStateManager(AtomicStateManager, BaseMembrane):
    def __init__(self, db_path: str = ".bos_atomic_states.db") -> None: ...
