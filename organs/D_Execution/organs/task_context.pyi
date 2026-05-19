from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any

class TaskType(Enum):
    ANCHORING = "anchoring"
    SCAFFOLDING = "scaffolding"
    IMPLEMENTATION = "implementation"
    POLISHING = "polishing"
    AD_HOC = "ad_hoc"

class TaskPriority(Enum):
    CRITICAL = 1
    HIGH = 2
    MEDIUM = 3
    LOW = 4
    IDLE = 5

class TaskStatus(Enum):
    PENDING = "pending"
    ASSIGNED = "assigned"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

@dataclass
class TaskConstraints:
    max_retries: int = ...
    timeout_seconds: float = ...
    required_tools: list[str] = field(default_factory=list)
    forbidden_tools: list[str] = field(default_factory=list)
    environment: dict[str, str] = field(default_factory=dict)
    metadata: dict[str, Any] = field(default_factory=dict)

@dataclass
class TaskContext:
    task_id: str
    task_type: str
    symphony_phase: int
    required_capabilities: list[str] = field(default_factory=list)
    priority: int = ...
    budget_eu: float = ...
    deadline: datetime | None = ...
    constraints: TaskConstraints = field(default_factory=TaskConstraints)
    parent_task_id: str | None = ...
    def to_dict(self) -> dict[str, Any]: ...
    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> TaskContext: ...
    @property
    def status(self) -> TaskStatus: ...
    @status.setter
    def status(self, value: TaskStatus) -> None: ...
    @property
    def assigned_worker(self) -> str | None: ...
    @assigned_worker.setter
    def assigned_worker(self, value: str | None) -> None: ...
    def is_high_priority(self) -> bool: ...
    def is_expensive(self) -> bool: ...
    def is_symphony_task(self) -> bool: ...

def create_symphony_task(
    task_id: str, phase: int, capabilities: list[str], priority: int = 3, budget_eu: float = 100.0
) -> TaskContext: ...
