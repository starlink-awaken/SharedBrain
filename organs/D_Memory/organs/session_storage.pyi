from datetime import datetime

from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

class BaseMembrane:
    def __init__(self, metadata_path: str = "unknown", **kwargs: object) -> None: ...
    def validate_internal_state(self) -> bool: ...

logger: Incomplete

class SessionStorageError(Exception): ...
class SessionNotFoundError(SessionStorageError): ...

class RoleWorkerSession(BaseMembrane):
    session_id: Incomplete
    role_id: Incomplete
    worker_id: Incomplete
    started_at: Incomplete
    last_active: Incomplete
    state_snapshot: Incomplete
    status: Incomplete
    memory_context_loaded: Incomplete
    memory_context_dump: Incomplete
    def __init__(
        self,
        session_id: str,
        role_id: str,
        worker_id: str,
        started_at: datetime,
        last_active: datetime,
        state_snapshot: dict | None = None,
        status: str = "active",
        memory_context_loaded: bool = False,
        memory_context_dump: dict | None = None,
    ) -> None: ...
    def to_dict(self) -> dict: ...
    @classmethod
    def from_dict(cls, data: dict) -> RoleWorkerSession: ...

class SessionStorage(BaseMembrane):
    db_path: Incomplete
    def __init__(self, db_path: str) -> None: ...
    def create(self, session: RoleWorkerSession) -> str: ...
    def get(self, session_id: str) -> RoleWorkerSession | None: ...
    def update(self, session: RoleWorkerSession) -> bool: ...
    def delete(self, session_id: str) -> bool: ...
    def end_session(self, session_id: str) -> bool: ...
    def list_sessions(
        self,
        role_id: str | None = None,
        worker_id: str | None = None,
        status: str = "active",
        limit: int = 100,
        offset: int = 0,
    ) -> list[RoleWorkerSession]: ...
    def cleanup_expired_sessions(self, timeout_seconds: int = 3600) -> int: ...
    def validate_internal_state(self) -> bool: ...
