import abc
from abc import ABC, abstractmethod
from collections.abc import Callable as Callable
from dataclasses import dataclass, field
from datetime import datetime

from _typeshed import Incomplete

from .exceptions import RouteConflictError as RouteConflictError

@dataclass
class RouteEntry:
    pattern: str
    target: str
    handler: Callable | None
    metadata: dict = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    hit_count: int = ...
    def to_dict(self) -> dict: ...

@dataclass
class Conflict:
    pattern1: str
    pattern2: str
    conflict_type: str
    severity: str
    description: str

class Target:
    identifier: Incomplete
    handler: Incomplete
    metadata: Incomplete
    def __init__(
        self, identifier: str, handler: Callable | None, metadata: dict | None = None
    ) -> None: ...

class IRouteRegistry(ABC, metaclass=abc.ABCMeta):
    @abstractmethod
    def register(self, pattern: str, target: str, handler: Callable = None) -> bool: ...
    @abstractmethod
    def unregister(self, pattern: str) -> bool: ...
    @abstractmethod
    def resolve(self, uri: str) -> Target | None: ...
    @abstractmethod
    def detect_conflicts(self) -> list[Conflict]: ...
    @abstractmethod
    def list_routes(self) -> list[RouteEntry]: ...

class RouteRegistry(IRouteRegistry):
    def __init__(self) -> None: ...
    def register(
        self, pattern: str, target: str, handler: Callable = None, metadata: dict = None
    ) -> bool: ...
    def unregister(self, pattern: str) -> bool: ...
    def resolve(self, uri: str) -> Target | None: ...
    def detect_conflicts(self) -> list[Conflict]: ...
    def list_routes(self) -> list[RouteEntry]: ...
