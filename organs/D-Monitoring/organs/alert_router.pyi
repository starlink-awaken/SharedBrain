import enum
from dataclasses import dataclass

from _typeshed import Incomplete

from nucleus.Z_Spore.interfaces.trace_context import TraceContext
from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
from nucleus.Z_Microkernel.organs.traced_decorator import traced as traced
from organs.D_Monitoring.organs.metrics_collector import MetricStats as MetricStats
from organs.D_Monitoring.organs.slo_recorder import SLOStatus as SLOStatus

class BaseMembrane:
    metadata_path: Incomplete
    def __init__(self, metadata_path: str = "unknown") -> None: ...

class AlertLevel(int, enum.Enum):
    INFO = 0
    WARNING = 1
    CRITICAL = 2
    EMERGENCY = 3

@dataclass
class Alert:
    level: AlertLevel
    domain: str
    endpoint: str
    message: str
    timestamp: float
    suppressed_until: float

class AlertRouter(BaseMembrane):
    def __init__(self, db_path: str = "data/db/organs/monitoring/alerts.db") -> None: ...
    def evaluate(
        self,
        metric_stats: MetricStats,
        slo_status: SLOStatus,
        trace_ctx: TraceContext | None = None,
    ) -> list[Alert]: ...
    def evaluate_batch(
        self, metric_stats_list: list[MetricStats], slo_status_map: dict[str, SLOStatus]
    ) -> list[Alert]: ...
    def route(self, alert: Alert) -> str: ...
