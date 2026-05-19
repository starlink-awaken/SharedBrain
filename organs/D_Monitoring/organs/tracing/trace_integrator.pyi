from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
from nucleus.Z_Spore.interfaces.trace_context import TraceContext
from organs.D_Monitoring.organs.alert_router import AlertRouter as AlertRouter
from organs.D_Monitoring.organs.metrics_collector import MetricsCollector as MetricsCollector
from organs.D_Monitoring.organs.slo_recorder import SLORecorder as SLORecorder

class BaseMembrane:
    def __init__(self, *args: object, **kwargs: object) -> None: ...

class TraceIntegrator(BaseMembrane):
    metrics_collector: Incomplete
    slo_recorder: Incomplete
    alert_router: Incomplete
    def __init__(
        self,
        metrics_db: str = "data/db/organs/monitoring/metrics.db",
        slo_db: str = "data/db/organs/monitoring/slo.db",
        alerts_db: str = "data/db/organs/monitoring/alerts.db",
    ) -> None: ...
    def on_request_start(
        self, trace_id: str, endpoint: str, role_id: str | None = None
    ) -> TraceContext: ...
    def on_request_end(
        self, trace: TraceContext, success: bool, error: str | None = None
    ) -> None: ...
