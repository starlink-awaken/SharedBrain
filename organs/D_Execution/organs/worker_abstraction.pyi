import abc
from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum

from _typeshed import Incomplete

class WorkerType(Enum):
    CLAUDE = "claude"
    GPT = "gpt"
    GEMINI = "gemini"
    LOCAL = "local"
    CUSTOM = "custom"

class WorkerStatus(Enum):
    IDLE = "idle"
    BUSY = "busy"
    OVERLOADED = "overloaded"
    OFFLINE = "offline"
    MAINTENANCE = "maintenance"

@dataclass
class WorkerCapability:
    max_context_length: int
    supported_languages: list[str]
    special_skills: list[str]
    performance_tier: int
    cost_per_eu: float
    def to_dict(self) -> dict: ...
    @classmethod
    def from_dict(cls, data: dict) -> WorkerCapability: ...

@dataclass
class WorkerMetrics:
    cpu_usage: float
    memory_usage: float
    active_sessions: int
    avg_response_time: float
    error_rate: float
    uptime: float
    def to_dict(self) -> dict: ...
    @classmethod
    def from_dict(cls, data: dict) -> WorkerMetrics: ...

class WorkerAbstract(ABC, metaclass=abc.ABCMeta):
    worker_id: Incomplete
    worker_type: Incomplete
    status: Incomplete
    capability: WorkerCapability | None
    metrics: WorkerMetrics | None
    last_heartbeat: Incomplete
    def __init__(self, worker_id: str, worker_type: WorkerType) -> None: ...
    @abstractmethod
    def initialize(self) -> bool: ...
    @abstractmethod
    def shutdown(self) -> bool: ...
    @abstractmethod
    def health_check(self) -> bool: ...
    @abstractmethod
    def get_metrics(self) -> WorkerMetrics: ...
    @abstractmethod
    def can_accept_role(self, role_profile: object) -> bool: ...
    def get_load_score(self) -> float: ...
    def commit_artifact(self, task_id: str, name: str, content: object) -> object | None: ...
    def commit_experience(
        self, task_id: str, experience: str, tags: list[str] | None = None
    ) -> object | None: ...
    def commit_error(self, task_id: str, error_msg: str) -> object | None: ...
    def to_dict(self) -> dict: ...
