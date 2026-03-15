import abc
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

from _typeshed import Incomplete

@dataclass
class Assumption:
    assumption_id: str
    description: str
    validity_condition: str
    impact_if_invalid: str
    status: str = ...

@dataclass
class UncertaintyInterval:
    metric_name: str
    bounds: tuple[float, float]
    confidence: float
    reasoning: str

@dataclass
class TransparencyAnnotation:
    perspectives_used: list[str]
    assumptions_made: list[Assumption]
    uncertainty_intervals: dict[str, UncertaintyInterval]
    confidence_level: float
    timestamp: datetime = field(default_factory=datetime.now)
    knowledge_sources: list[str] = field(default_factory=list)

@dataclass
class CognitiveResult:
    success: bool
    output_data: dict[str, Any]
    transparency: TransparencyAnnotation
    execution_time_ms: float
    error: str | None = ...

class ICognitiveOperation(ABC, metaclass=abc.ABCMeta):
    config: Incomplete
    def __init__(self, config: Any) -> None: ...
    @abstractmethod
    def execute(self, *args, **kwargs) -> CognitiveResult: ...
    @abstractmethod
    def validate_input(self, *args, **kwargs) -> bool: ...

@dataclass
class OperationContext:
    audit_id: str
    perspectives: list[str]
    scenarios: list[str]
    parent_operation: str | None = ...
    execution_depth: int = ...
    metadata: dict[str, Any] = field(default_factory=dict)
