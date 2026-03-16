import abc
from abc import ABC, abstractmethod

from _typeshed import Incomplete

__all__ = ['IURIRouter', 'URIRouterProxy']

IURIRouter: Incomplete

class IURIRouter(ABC, metaclass=abc.ABCMeta):
    @abstractmethod
    def resolve_uri(self, uri: str) -> str | None: ...
    @abstractmethod
    def register_route(self, pattern: str, target_id: str) -> bool: ...

class URIRouterProxy(IURIRouter):
    def __init__(self, synapse_registry=None) -> None: ...
    def resolve_uri(self, uri: str) -> str | None: ...
    def register_route(self, pattern: str, target_id: str) -> bool: ...
