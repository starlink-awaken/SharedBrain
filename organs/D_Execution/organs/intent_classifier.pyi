from dataclasses import dataclass, field
from enum import Enum
from typing import Any

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

class BaseMembrane:
    def __init__(self, *args: object, **kwargs: Any) -> None: ...

class ComplexityLevel(Enum):
    SIMPLE = "SIMPLE"
    MODERATE = "MODERATE"
    COMPLEX = "COMPLEX"

@dataclass
class ClassificationResult:
    level: ComplexityLevel
    confidence: float
    rationale: str
    suggested_swarm_size: int
    suggested_roles: list[str] = field(default_factory=list)

class IntentClassifier(BaseMembrane):
    def __init__(self, llm_enhance: bool = False) -> None: ...
    def classify(self, intent_text: str) -> ClassificationResult: ...
    def should_use_swarm(self, intent_text: str) -> bool: ...
    def suggest_spore_count(self, intent_text: str) -> int: ...
