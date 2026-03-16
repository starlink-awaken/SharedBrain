from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

from .ils_plugins import AuthorizerPlugin as AuthorizerPlugin
from .ils_plugins import EventLoggerPlugin as EventLoggerPlugin
from .ils_plugins import HealthCheckerPlugin as HealthCheckerPlugin
from .ils_types import ActionIntent as ActionIntent
from .ils_types import Event as Event

BaseMembrane = object

class DefaultAuthorizer(AuthorizerPlugin, BaseMembrane):
    def authorize(self, intent: ActionIntent, actor_layer: int) -> tuple[bool, str, str]: ...

class DefaultEventLogger(EventLoggerPlugin, BaseMembrane):
    def __init__(self) -> None: ...
    def log(self, event: Event) -> None: ...
    def get_events(self) -> list[Event]: ...
    def clear(self) -> None: ...

class DefaultHealthChecker(HealthCheckerPlugin, BaseMembrane):
    def get_system_health(self) -> tuple[float, str]: ...
