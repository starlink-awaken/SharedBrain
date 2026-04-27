from dataclasses import dataclass
from datetime import datetime
from typing import Any, Protocol

from _typeshed import Incomplete

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

from .binding_strategies import BindingStrategy as BindingStrategy
from .worker_abstraction import WorkerStatus as WorkerStatus
from .worker_registry import WorkerRegistry as WorkerRegistry

SessionStorageSession: Incomplete
SessionStorage: Incomplete
SessionStorageError: Incomplete

class SessionStorageError(Exception): ...

logger: Incomplete

class IRoleManager(Protocol):
    def get_role(self, role_id: str) -> Any: ...
    def update_role(self, role_id: str, updates: dict) -> bool: ...

class IRoleMemoryManager(Protocol):
    def load_context(self, role_id: str) -> Any: ...
    def clear_working_memory(self, role_id: str) -> None: ...
    def describe_role_runtime(self, role_id: str) -> dict[str, Any]: ...

class MappingError(Exception): ...
class NoAvailableWorkerError(MappingError): ...
class RoleNotFoundError(MappingError): ...

RoleWorkerSession = SessionStorageSession

@dataclass
class RoleWorkerSession:
    session_id: str
    role_id: str
    worker_id: str
    started_at: datetime
    last_active: datetime
    state_snapshot: dict | None = ...
    memory_context_loaded: bool = ...
    status: str = ...

class BaseMembrane:
    metadata_path: Incomplete
    organ_name: Incomplete
    organ_id: str
    def __init__(self, metadata_path: str = "unknown") -> None: ...
    def initialize(self) -> None: ...
    def shutdown(self) -> None: ...
    def call(self, *a: object, **kw: Any): ...
    @property
    def status(self): ...
    @status.setter
    def status(self, v) -> None: ...

class RoleWorkerMapper(BaseMembrane):
    role_manager: Incomplete
    worker_registry: Incomplete
    strategy: Incomplete
    memory_manager: Incomplete
    session_storage: Incomplete
    def __init__(
        self,
        role_manager: IRoleManager,
        worker_registry: WorkerRegistry,
        strategy: BindingStrategy,
        memory_manager: IRoleMemoryManager | None = None,
        session_storage: SessionStorage | None = None,
    ) -> None: ...
    def assume_role(self, role_id: str, context: dict | None = None) -> str: ...
    def release_role(self, session_id: str) -> bool: ...
