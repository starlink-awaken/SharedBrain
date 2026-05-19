import abc
from abc import ABC, abstractmethod

from _typeshed import Incomplete

from .worker_abstraction import WorkerAbstract as WorkerAbstract
from .worker_abstraction import WorkerStatus as WorkerStatus

class BindingStrategy(ABC, metaclass=abc.ABCMeta):
    @abstractmethod
    def select_worker(
        self, role_profile: object, available_workers: list[WorkerAbstract]
    ) -> WorkerAbstract | None: ...
    @abstractmethod
    def should_rebind(self, role_id: str, current_worker: WorkerAbstract) -> bool: ...

class OnDemandBinding(BindingStrategy):
    def select_worker(
        self, role_profile: object, available_workers: list[WorkerAbstract]
    ) -> WorkerAbstract | None: ...
    def should_rebind(self, role_id: str, current_worker: WorkerAbstract) -> bool: ...

class LongTermBinding(BindingStrategy):
    def __init__(self) -> None: ...
    def select_worker(
        self, role_profile: object, available_workers: list[WorkerAbstract]
    ) -> WorkerAbstract | None: ...
    def should_rebind(self, role_id: str, current_worker: WorkerAbstract) -> bool: ...

class HybridBinding(BindingStrategy):
    core_role_types: Incomplete
    long_term: Incomplete
    on_demand: Incomplete
    def __init__(self, core_role_types: list[str]) -> None: ...
    def select_worker(
        self, role_profile: object, available_workers: list[WorkerAbstract]
    ) -> WorkerAbstract | None: ...
    def should_rebind(self, role_id: str, current_worker: WorkerAbstract) -> bool: ...
