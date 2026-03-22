from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any

class ConstraintType(Enum):
    NAMING = "naming"
    DEPENDENCY = "dependency"
    ACCESS_CONTROL = "access"
    RESOURCE_LIMIT = "resource"
    TEMPORAL = "temporal"
    CUSTOM = "custom"

class TriggerType(Enum):
    ON_ACCESS = "on_access"
    PRE_WRITE = "pre_write"
    POST_WRITE = "post_write"
    ON_DEMAND = "on_demand"

@dataclass
class Constraint:
    id: str
    name: str
    constraint_type: ConstraintType
    rule: str
    severity: str = ...
    message: str = ...
    enabled: bool = ...
    def to_dict(self) -> dict[str, Any]: ...

@dataclass
class Trigger:
    id: str
    name: str
    trigger_type: TriggerType
    condition: str
    action: str
    priority: int = ...
    enabled: bool = ...
    def to_dict(self) -> dict[str, Any]: ...

@dataclass
class MembraneSpec:
    name: str
    version: str
    authority: str
    constraints: list[Constraint] = field(default_factory=list)
    triggers: list[Trigger] = field(default_factory=list)
    interfaces: dict[str, Any] = field(default_factory=dict)
    metadata: dict[str, Any] = field(default_factory=dict)
    @classmethod
    def from_yaml(cls, yaml_path: str) -> MembraneSpec: ...
    @classmethod
    def from_dict(cls, data: dict) -> MembraneSpec: ...
    def to_dict(self) -> dict[str, Any]: ...

@dataclass
class ValidationResult:
    success: bool
    constraint_id: str | None = ...
    message: str = ...
    severity: str = ...
    details: dict[str, Any] = field(default_factory=dict)
    def to_dict(self) -> dict[str, Any]: ...

@dataclass
class Operation:
    id: str
    source: str
    target: str
    operation_type: str
    payload: dict[str, Any]
    timestamp: datetime = field(default_factory=datetime.now)
    context: dict[str, Any] = field(default_factory=dict)
    def to_dict(self) -> dict[str, Any]: ...
    @classmethod
    def from_dict(cls, data: dict) -> Operation: ...
