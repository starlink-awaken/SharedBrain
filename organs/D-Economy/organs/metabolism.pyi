from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

BaseMembrane = object
logger: Incomplete

class StarvationError(Exception): ...

class MetabolicMonitor(BaseMembrane):
    pid: Incomplete
    worker_id: Incomplete
    budget_eu: Incomplete
    remaining_eu: Incomplete
    check_interval: Incomplete
    process: Incomplete
    def __init__(
        self, pid: int, worker_id: str, budget_eu: float, check_interval: float = 1.0
    ) -> None: ...
    def start(self) -> None: ...
    def stop(self) -> float: ...
