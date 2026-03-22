import abc
from abc import ABC, abstractmethod
from typing import Any

from _typeshed import Incomplete

__all__ = ["IExecutionCoordinator", "ExecutionCoordinatorProxy"]

class IExecutionCoordinator(ABC, metaclass=abc.ABCMeta):
    @abstractmethod
    def coordinate_phase(self, phase: int, context: dict[str, Any]) -> bool: ...
    @abstractmethod
    def rollback_execution(self, flow_id: str) -> bool: ...

class ExecutionCoordinatorProxy(IExecutionCoordinator):
    PHASE_NAMES: Incomplete
    def __init__(self, atomic_state_manager=None) -> None: ...
    def coordinate_phase(self, phase: int, context: dict[str, Any]) -> bool: ...
    def rollback_execution(self, flow_id: str) -> bool: ...
    def get_flow_state(self, flow_id: str) -> dict[str, Any]: ...
