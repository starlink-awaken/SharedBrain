from collections.abc import Callable as Callable

from _typeshed import Incomplete
from engine.consensus_monitor import ConsensusMonitor as ConsensusMonitor
from engine.hatcher import Hatcher as Hatcher
from engine.spore_registry import SporeRegistry as SporeRegistry
from engine.swarm_result_collector import SwarmResultCollector as SwarmResultCollector

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
from nucleus.Z_Spore.interfaces.swarm import (
    ISwarmLifecycle,
    WorkerBundle,
    WorkerHandle,
    WorkerState,
)
from nucleus.Z_Spore.interfaces.swarm import TaskResult as TaskResult
from organs.D_Execution.organs.engine.hatcher import HatchError as HatchError
from organs.D_Execution.organs.engine.hatcher import HatchTimeoutError as HatchTimeoutError
from organs.D_Execution.organs.engine.spore_registry import SporeNotFoundError as SporeNotFoundError

SporeNotFoundError = Exception
HatchError = Exception
HatchTimeoutError = Exception
NectarEngine: Incomplete
CrystallizationGate: Incomplete
logger: Incomplete

class InvalidTransitionError(RuntimeError): ...
class WorkerNotFoundError(LookupError): ...

class SwarmLifecycleManager(BaseMembrane, ISwarmLifecycle):
    def __init__(
        self, spore_registry: SporeRegistry | None = None, hatcher: Hatcher | None = None
    ) -> None: ...
    def initialize(self) -> None: ...
    def shutdown(self) -> None: ...
    def hatch(
        self, spore_id: str, task_prompt: str, eu_budget: float, soul_context: dict | None = None
    ) -> WorkerHandle: ...
    def reap(self, handle: WorkerHandle, reason: str = "explicit_reap") -> WorkerBundle: ...
    def list_active(self) -> list[WorkerHandle]: ...
    def list_active_threads(self) -> list[WorkerHandle]: ...
    def ping_heartbeat(self, worker_id: str) -> None: ...
    def get_stale_workers(self) -> list[str]: ...
    def spawn(
        self,
        capability: str,
        eu_budget: float,
        task_prompt: str,
        cost_class: str | None = None,
        soul_context: dict | None = None,
    ) -> WorkerHandle: ...
    def dispatch_parallel(
        self,
        capabilities: list[str],
        task_prompt: str,
        eu_budget: float = 0.0,
        consensus_threshold: float = 0.5,
        soul_context: dict | None = None,
    ) -> list[WorkerHandle]: ...
    def set_soul_context(self, soul_context: dict | None) -> None: ...
    def reap_by_id(self, worker_id: str, reason: str = "explicit_reap") -> WorkerBundle: ...
    def update_state(self, worker_id: str, new_state: WorkerState) -> None: ...
    def record_task_result(self, result: TaskResult) -> None: ...
    def touch_heartbeat(self, worker_id: str) -> None: ...
    def register_state_change_callback(
        self, callback: Callable[[str, WorkerState, WorkerState], None]
    ) -> None: ...
    def get_handle(self, worker_id: str) -> WorkerHandle: ...
    def all_handles(self) -> dict[str, WorkerHandle]: ...
