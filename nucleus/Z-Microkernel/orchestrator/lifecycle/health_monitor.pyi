import threading
from collections.abc import Callable as Callable
from dataclasses import dataclass
from typing import Any

from _typeshed import Incomplete

from nucleus.Z_Spore.interfaces import IOrgan as IOrgan

@dataclass
class HealthCheckResult:
    component: str
    status: str
    details: dict[str, Any]
    timestamp: float
    duration_ms: float

class HealthMonitor(IOrgan):
    metadata_path: str
    organ_name: str
    organ_id: Incomplete
    status: str
    config: Incomplete
    check_interval: Incomplete
    health_threshold: Incomplete
    health_checks: dict[str, Callable[[], dict[str, Any]]]
    health_history: list[HealthCheckResult]
    monitor_thread: threading.Thread | None
    monitor_stop_event: Incomplete
    def __init__(self, config: dict[str, Any] | None = None) -> None: ...
    def initialize(self) -> None: ...
    def shutdown(self) -> None: ...
    def register_health_check(
        self, component_name: str, check_func: Callable[[], dict[str, Any]]
    ) -> None: ...
    def unregister_health_check(self, component_name: str) -> None: ...
    def run_single_health_check(self, component_name: str) -> HealthCheckResult: ...
    def run_all_health_checks(self) -> dict[str, HealthCheckResult]: ...
    def get_health_status(self) -> dict[str, Any]: ...
    def start_monitoring(self) -> None: ...
    def stop_monitoring(self) -> None: ...
    def get_component_health(self, component_name: str) -> HealthCheckResult | None: ...
    def get_health_history(
        self, component_name: str | None = None, limit: int = 10
    ) -> list[HealthCheckResult]: ...

def get_health_monitor(config: dict[str, Any] | None = None) -> HealthMonitor: ...
