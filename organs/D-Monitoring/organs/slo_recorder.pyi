from dataclasses import dataclass

from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
from organs.D_Monitoring.slo_dashboard import SLODashboard as SLODashboard
from organs.D_Monitoring.slo_dashboard import get_slo_dashboard as get_slo_dashboard

class BaseMembrane:
    metadata_path: Incomplete
    def __init__(self, metadata_path: str = "unknown") -> None: ...

@dataclass
class SLOStatus:
    endpoint: str
    p95_ms: float
    availability: float
    sample_count: int
    p95_ok: bool
    availability_ok: bool
    slo_ok: bool

class SLORecorder(BaseMembrane):
    def __init__(
        self,
        db_path: str = "data/db/organs/monitoring/slo.db",
        p95_threshold_ms: float = ...,
        availability_threshold: float = ...,
        dashboard: SLODashboard | None = None,
    ) -> None: ...
    def record(self, endpoint: str, latency_ms: float, success: bool) -> None: ...
    def get_slo_status(self, window_minutes: int = 60) -> dict[str, SLOStatus]: ...
