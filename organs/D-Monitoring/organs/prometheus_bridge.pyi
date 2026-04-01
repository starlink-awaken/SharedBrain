import time
from dataclasses import dataclass, field

from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

class BaseMembrane:
    metadata_path: Incomplete
    def __init__(self, metadata_path: str = "unknown") -> None: ...

@dataclass
class _MetricSample:
    labels: dict[str, str]
    value: float
    timestamp: float = field(default_factory=time.time)

@dataclass
class _MetricDescriptor:
    name: str
    help_text: str
    metric_type: str
    label_names: list[str]
    samples: dict[str, _MetricSample] = field(default_factory=dict)

class PrometheusBridge(BaseMembrane):
    def __init__(self, namespace: str = "") -> None: ...
    def register_gauge(
        self, name: str, help_text: str, label_names: list[str] | None = None
    ) -> None: ...
    def register_counter(
        self, name: str, help_text: str, label_names: list[str] | None = None
    ) -> None: ...
    def set_gauge(self, name: str, value: float, labels: dict[str, str] | None = None) -> None: ...
    def increment_counter(
        self, name: str, amount: float = 1.0, labels: dict[str, str] | None = None
    ) -> None: ...
    def expose_metrics(self) -> str: ...
    def list_metrics(self) -> list[str]: ...
    def reset(self) -> None: ...
