from dataclasses import dataclass
from enum import StrEnum
from typing import Any

__all__ = ["CognitiveLoopPhase", "LoopIteration", "CognitiveLoop"]

class CognitiveLoopPhase(StrEnum):
    OBSERVE = "observe"
    THINK = "think"
    ACT = "act"
    LEARN = "learn"

@dataclass
class LoopIteration:
    id: str
    phase: CognitiveLoopPhase
    inputs: dict[str, Any]
    outputs: dict[str, Any]
    started_at: str
    completed_at: str | None = ...
    duration_ms: float | None = ...

class CognitiveLoop:
    def __init__(self, db_path: str | None = None) -> None: ...
    def run_iteration(self, context: dict[str, Any]) -> LoopIteration: ...
    def get_history(self, limit: int = 10) -> list[LoopIteration]: ...
    def get_current_phase(self) -> CognitiveLoopPhase: ...
    def reset(self) -> None: ...
