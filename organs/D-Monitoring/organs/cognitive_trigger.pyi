from typing import Any

from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
from organs.D_Monitoring.organs.alert_router import Alert

__all__ = ['CognitiveTrigger']

class BaseMembrane:
    def __init__(self, *args, **kwargs) -> None: ...

class CognitiveTrigger(BaseMembrane):
    auto_respond: Incomplete
    def __init__(self, auto_respond: bool = True, min_level: str = 'CRITICAL') -> None: ...
    def handle_alerts(self, alerts: list[Alert]) -> list[str]: ...
    def attach_to(self, router: Any) -> None: ...
