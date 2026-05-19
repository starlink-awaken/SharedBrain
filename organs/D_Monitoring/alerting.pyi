from collections.abc import Sequence
from dataclasses import dataclass, field
from datetime import datetime
from typing import Literal

from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

class BaseMembrane:
    def __init__(self, *args: object, **kwargs: object) -> None: ...

@dataclass
class Alert:
    name: str
    severity: Literal["info", "warning", "critical"]
    message: str
    labels: dict[str, str] = field(default_factory=dict)
    fired_at: datetime = field(default_factory=Incomplete)

@dataclass
class AlertRule:
    name: str
    condition: str
    severity: Literal["info", "warning", "critical"]
    message: str = ...
    cooldown_seconds: int = ...

class WebhookAlerter(BaseMembrane):
    webhook_url: Incomplete
    platform: Incomplete
    def __init__(
        self, webhook_url: str, *, platform: Literal["slack", "discord"] = "slack"
    ) -> None: ...
    async def send(self, alert: Alert) -> bool: ...

class AlertManager(BaseMembrane):
    def __init__(self, rules: Sequence[AlertRule], alerters: Sequence[WebhookAlerter]) -> None: ...
    async def evaluate(self, metrics: dict[str, float]) -> list[Alert]: ...
    async def fire(self, alert: Alert) -> None: ...
    def is_in_cooldown(self, alert_name: str) -> bool: ...

def load_alert_rules(config_path: str) -> list[AlertRule]: ...
