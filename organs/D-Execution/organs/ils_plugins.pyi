import abc
from abc import abstractmethod

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

from .ils_types import ActionIntent as ActionIntent
from .ils_types import Event as Event

BaseMembrane = object
Type: Infrastructure

class AuthorizerPlugin(BaseMembrane, metaclass=abc.ABCMeta):
    @abstractmethod
    def authorize(self, intent: ActionIntent, actor_layer: int) -> tuple[bool, str, str]: ...

class EventLoggerPlugin(BaseMembrane, metaclass=abc.ABCMeta):
    @abstractmethod
    def log(self, event: Event) -> None: ...

class HealthCheckerPlugin(BaseMembrane, metaclass=abc.ABCMeta):
    @abstractmethod
    def get_system_health(self) -> tuple[float, str]: ...
