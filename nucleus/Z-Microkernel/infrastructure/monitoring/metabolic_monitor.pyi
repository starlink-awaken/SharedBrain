import threading
from collections.abc import Callable as Callable
from dataclasses import dataclass
from enum import Enum
from typing import Any

from _typeshed import Incomplete

from nucleus.Z_Spore.interfaces import IOrgan as IOrgan

class ResourceType(Enum):
    CPU = "cpu"
    MEMORY = "memory"
    DISK = "disk"
    NETWORK = "network"
    ENERGY_UNITS = "eu"

@dataclass
class ResourceUsage:
    resource_type: ResourceType
    current_usage: float
    peak_usage: float
    average_usage: float
    timestamp: float
    unit: str
    threshold: float

@dataclass
class MetabolicRate:
    resource_type: ResourceType
    rate_per_second: float
    window_start: float
    window_end: float
    total_consumed: float

class MetabolicMonitor(IOrgan):
    metadata_path: str
    organ_name: str
    organ_id: Incomplete
    status: str
    config: dict[str, Any]
    monitor_interval: float
    history_window: float
    cpu_threshold: float
    memory_threshold: float
    eu_starvation_threshold: float
    resource_usage: dict[str, ResourceUsage]
    metabolic_rates: dict[str, MetabolicRate]
    usage_history: dict[str, list[ResourceUsage]]
    eu_balances: dict[str, dict[str, float]]
    threshold_callback: Callable[[str, ResourceType, float], None] | None
    monitor_thread: threading.Thread | None
    monitor_stop_event: threading.Lock
    def __init__(self, config: dict[str, Any] | None = None) -> None: ...
    def initialize(self) -> None: ...
    def shutdown(self) -> None: ...
    def start_monitoring(self) -> None: ...
    def stop_monitoring(self) -> None: ...
    def update_resource_usage(
        self,
        component_id: str,
        resource_type: ResourceType,
        current_usage: float,
        unit: str,
        threshold: float = 100.0,
    ) -> None: ...
    def register_component(
        self, component_id: str, initial_budget: float | None = None
    ) -> None: ...
    def unregister_component(self, component_id: str) -> None: ...
    def consume_eu(self, component_id: str, amount: float) -> bool: ...
    def get_eu_balance(self, component_id: str) -> dict[str, float] | None: ...
    def is_starving(self, component_id: str) -> bool: ...
    def get_resource_usage(self, component_id: str) -> ResourceUsage | None: ...
    def get_metabolic_rate(self, component_id: str) -> MetabolicRate | None: ...
    def get_usage_history(
        self, component_id: str, resource_type: ResourceType | None = None
    ) -> list[ResourceUsage]: ...
    def set_threshold_callback(
        self, callback: Callable[[str, ResourceType, float], None]
    ) -> None: ...
    def get_status(self) -> dict[str, Any]: ...

def get_metabolic_monitor(config: dict[str, Any] | None = None) -> MetabolicMonitor: ...
