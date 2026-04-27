import time as _time
from dataclasses import dataclass
from dataclasses import field as _field
from typing import Any

from _typeshed import Incomplete

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
from nucleus.Z_Spore.interfaces.swarm import WorkerHandle as SwarmWorkerHandle

class WorkerState:
    ACTIVE: str

@dataclass
class WorkerHandle:
    worker_id: str
    spore_id: str
    pid: int
    state: object
    eu_budget: float
    eu_consumed: float = ...
    started_at: float = _field(default_factory=_time.time)
    last_heartbeat: float = _field(default_factory=_time.time)
    capabilities: list = _field(default_factory=list)
    process: object = _field(default=None, repr=False)

HAS_SYNAPSE_REGISTRY: bool

class BaseMembrane:
    def __init__(self, *args: object, **kwargs: Any) -> None: ...

logger: Incomplete

class CapabilityMatcher(BaseMembrane):
    TIER1_CONFIDENCE_THRESHOLD: float
    TIER2_SIMILARITY_THRESHOLD: float
    role_manager: Incomplete
    def __init__(self, role_manager: Any = None) -> None: ...
    def match(
        self, required_capability: str, available_workers: list[SwarmWorkerHandle]
    ) -> SwarmWorkerHandle | None: ...
    def match_from_registry(self, required_capability: str) -> SwarmWorkerHandle | None: ...
