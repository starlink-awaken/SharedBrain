import threading
from typing import Any

from _typeshed import Incomplete

from organs.D_Execution.organs.engine.agent_daemon_base import AgentDaemonBase as AgentDaemonBase
from organs.D_Execution.organs.worker_profile import WORKER_REGISTRY as WORKER_REGISTRY
from organs.D_Execution.organs.worker_profile import get_worker_profile as get_worker_profile

HAS_WORKER_PROFILE: bool

class UniversalWorker(AgentDaemonBase):
    config: Incomplete
    max_concurrency: Incomplete
    trust_score: Incomplete
    handler_type: Incomplete
    endpoint: Incomplete
    def __init__(self, config: dict[str, Any]) -> None: ...
    def process_task(self, payload: dict[str, Any]) -> dict[str, Any]: ...
    def get_health_report(self) -> dict[str, Any]: ...

class WorkerManager:
    config_path: Incomplete
    config: Incomplete
    workers: list[UniversalWorker]
    threads: list[threading.Thread]
    def __init__(self, config_path: str = "Z-Microkernel/config/workers.yaml") -> None: ...
    def start_all(self) -> None: ...
    def start_worker(self, worker_id: str) -> None: ...
    def stop_all(self) -> None: ...
    def get_status(self) -> dict[str, Any]: ...
