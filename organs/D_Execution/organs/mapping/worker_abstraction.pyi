from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from _typeshed import Incomplete

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

class WorkerStatus(Enum):
    IDLE = "idle"
    BUSY = "busy"
    OFFLINE = "offline"
    SUSPENDED = "suspended"
    ERROR = "error"

@dataclass
class WorkerCapability:
    capability: str
    confidence: float = ...
    metadata: dict[str, Any] = field(default_factory=dict)

@dataclass
class WorkerMetrics:
    current_load: int = ...
    total_completed: int = ...
    total_failed: int = ...
    avg_response_time: float = ...
    last_heartbeat: float = ...

class WorkerAbstract(BaseMembrane):
    worker_id: Incomplete
    instance_id: Incomplete
    persona: Incomplete
    capabilities: Incomplete
    max_concurrency: Incomplete
    endpoint: Incomplete
    def __init__(
        self,
        worker_id: str,
        instance_id: str,
        persona: str,
        capabilities: list[WorkerCapability],
        max_concurrency: int = 1,
        endpoint: str = "local",
    ) -> None: ...
    @property
    def status(self) -> WorkerStatus: ...
    @status.setter
    def status(self, value: WorkerStatus) -> None: ...
    @property
    def metrics(self) -> WorkerMetrics: ...
    def can_accept_task(self) -> bool: ...
    def matches_capability(self, required_capability: str) -> bool: ...
    def increment_load(self) -> None: ...
    def decrement_load(self) -> None: ...
    def record_completion(self, success: bool, response_time: float) -> None: ...
    def update_heartbeat(self, timestamp: float) -> None: ...
    def to_dict(self) -> dict[str, Any]: ...
    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> WorkerAbstract: ...
