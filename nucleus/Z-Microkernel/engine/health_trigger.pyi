from collections.abc import Callable
from typing import Any

from _typeshed import Incomplete

from nucleus.Z_Microkernel.engine.metrics_oracle import MetricsOracle as MetricsOracle

class HealthThresholdTrigger:
    oracle: Incomplete
    threshold: Incomplete
    check_interval: Incomplete
    handlers: list[Callable[[float, dict[str, object]], Any]]
    running: bool
    def __init__(self, threshold: float = 0.8, check_interval: float = 60.0) -> None: ...
    def add_handler(self, handler: Callable[[float, dict[str, object]], Any]) -> None: ...
    async def start(self) -> None: ...
    def stop(self) -> None: ...
