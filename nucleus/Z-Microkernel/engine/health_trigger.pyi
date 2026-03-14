from _typeshed import Incomplete
from nucleus.Z_Microkernel.engine.metrics_oracle import MetricsOracle as MetricsOracle
from typing import Any, Callable

class HealthThresholdTrigger:
    oracle: Incomplete
    threshold: Incomplete
    check_interval: Incomplete
    handlers: list[Callable[[float, dict], Any]]
    running: bool
    def __init__(self, threshold: float = 0.8, check_interval: float = 60.0) -> None: ...
    def add_handler(self, handler: Callable[[float, dict], Any]): ...
    async def start(self) -> None: ...
    def stop(self) -> None: ...
