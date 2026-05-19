import time
from collections.abc import Callable
from dataclasses import dataclass, field

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

BaseMembrane = object

@dataclass
class EUAlert:
    agent_id: str
    current_balance: float
    threshold: float
    alert_type: str
    timestamp: float = field(default_factory=time.time)

class EUMonitor(BaseMembrane):
    LOW_BALANCE_THRESHOLD: float
    CHECK_INTERVAL: float
    def __init__(self, ledger: object) -> None: ...
    def register_alert_callback(self, callback: Callable[[EUAlert], None]) -> None: ...
    def start(self) -> None: ...
    def stop(self) -> None: ...
    def check_now(self) -> list[EUAlert]: ...
    def get_recent_alerts(self, limit: int = 50) -> list[EUAlert]: ...
