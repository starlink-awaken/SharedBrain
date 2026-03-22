from enum import StrEnum
from typing import Any

from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
from organs.D_Execution.organs.swarm_lifecycle_manager import (
    SwarmLifecycleManager as SwarmLifecycleManager,
)

class WorkerState(StrEnum):
    IDLE = "IDLE"
    BUSY = "BUSY"
    DRAINING = "DRAINING"
    DEAD = "DEAD"

class WorkerNode(BaseMembrane):
    DEFAULT_CAPABILITIES: list[str]
    MAX_CONCURRENT: int
    node_id: Incomplete
    capabilities: list[str]
    persona: str
    def __init__(
        self, node_id: str, capabilities: list[str] | None = None, spore_template: str | None = None
    ) -> None: ...
    def declare_capabilities(self) -> dict[str, list[str]]: ...
    def can_handle(self, capability_hint: str) -> bool: ...
    def get_load_score(self) -> float: ...
    def assign_task(self, task_envelope: dict[str, Any]) -> dict[str, Any]: ...
    def complete_task(self, task_id: str, result: dict[str, Any]) -> None: ...
    def start(self) -> None: ...
    def stop(self) -> None: ...
    def heartbeat(self) -> dict[str, Any]: ...
    def differentiate(self, spore_dna: dict[str, Any]) -> None: ...

Worker_node = WorkerNode
