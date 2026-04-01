import threading
import types
from contextlib import AbstractContextManager as ContextManager
from typing import Any

from _typeshed import Incomplete

from nucleus.Z_Microkernel.organs.paths import ProjectPaths as ProjectPaths
from nucleus.Z_Spore.init.lifecycle_mixin import LifecycleMixin as LifecycleMixin
from nucleus.Z_Spore.init.metadata_mixin import MetadataLoaderMixin as MetadataLoaderMixin
from nucleus.Z_Spore.init.registry_mixin import RegistryClientMixin as RegistryClientMixin
from nucleus.Z_Spore.interfaces import IOrgan as IOrgan
from nucleus.Z_Spore.membrane.audit_logger import AuditLogger as AuditLogger
from nucleus.Z_Spore.membrane.exceptions import MembraneViolationError as MembraneViolationError
from nucleus.Z_Spore.membrane.membrane_validator import MembraneValidator as MembraneValidator
from nucleus.Z_Spore.membrane.membrane_validator import Operation as Operation
from nucleus.Z_Spore.membrane.trigger_engine import HookPhase as HookPhase
from nucleus.Z_Spore.membrane.trigger_engine import TriggerEngine as TriggerEngine

from ..infrastructure.storage.persistence_provider import PersistenceProvider as PersistenceProvider
from ..utilities.rwlock import RWLock as RWLock

class PersistenceProvider:
    @staticmethod
    def get_connection(db_path, timeout: float = 5.0): ...

class RWLock:
    def __init__(self) -> None: ...
    def acquire_read(self) -> None: ...
    def release_read(self) -> None: ...
    def acquire_write(self) -> None: ...
    def release_write(self) -> None: ...
    def read_lock(self) -> ContextManager: ...
    def write_lock(self) -> ContextManager: ...

class _LockContext:
    def __init__(self, lock: threading.Lock) -> None: ...
    def __enter__(self): ...
    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: types.TracebackType | None,
    ): ...

class _AuditCacheManager:
    @classmethod
    def check(cls, key: str) -> bool | None: ...
    @classmethod
    def update(cls, key: str, result: bool): ...

class _SandboxManager:
    @classmethod
    def activate(cls) -> None: ...
    @classmethod
    def is_active(cls) -> bool: ...
    @classmethod
    def deactivate(cls) -> None: ...
    @classmethod
    def get_ref_count(cls) -> int: ...
    @classmethod
    def get_stats(cls) -> dict: ...

def membrane_audit_hook(event: str, args: tuple[Any, ...]) -> None: ...

MembraneViolationError = PermissionError

def register_membrane_runtime_hook(hook: Callable[[str, str, str], None]) -> None: ...

class BaseMembrane(LifecycleMixin, MetadataLoaderMixin, RegistryClientMixin, IOrgan):
    @classmethod
    def initialize_membrane_system(
        cls,
        validator: MembraneValidator = None,
        trigger_engine: TriggerEngine = None,
        audit_logger: AuditLogger = None,
        spec_paths: list[str] = None,
    ) -> None: ...
    @classmethod
    def get_validator(cls) -> MembraneValidator | None: ...
    @classmethod
    def get_trigger_engine(cls) -> TriggerEngine | None: ...
    @classmethod
    def get_audit_logger(cls) -> AuditLogger | None: ...
    @classmethod
    def is_membrane_system_initialized(cls) -> bool: ...
    metadata_path: Incomplete
    organ_name: Incomplete
    organ_id: Incomplete
    status: str
    energy_consumed: float
    def __init__(self, metadata_path: str = "unknown") -> None: ...
    def call(self, action: str, params: dict[str, Any] = None) -> dict[str, Any]: ...
