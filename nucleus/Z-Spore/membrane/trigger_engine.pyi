from collections.abc import Callable as Callable
from dataclasses import dataclass
from enum import Enum
from typing import Any

from .membrane_validator import MembraneValidator as MembraneValidator
from .models import Operation as Operation

class HookPhase(Enum):
    ON_ACCESS = "on_access"
    PRE_WRITE = "pre_write"
    POST_WRITE = "post_write"
    TRIGGER = "trigger"

@dataclass
class HookRegistration:
    phase: HookPhase
    handler: Callable[[Operation], Any]
    priority: int = ...
    filter_condition: str | None = ...

class TriggerEngine:
    def __init__(self, validator: MembraneValidator) -> None: ...
    def on_access(self, operation: Operation) -> bool: ...
    def pre_write(self, operation: Operation) -> bool: ...
    def post_write(self, operation: Operation) -> None: ...
    def trigger(self, condition: str, context: dict[str, Any]) -> bool: ...
    def register_hook(
        self,
        phase: HookPhase,
        handler: Callable[[Operation], Any],
        priority: int = 0,
        filter_condition: str | None = None,
    ) -> None: ...
    def unregister_hooks(
        self, phase: HookPhase, handler: Callable[[Operation], Any] | None = None
    ) -> int: ...
    def clear_all_hooks(self) -> None: ...
    def get_hook_count(self, phase: HookPhase | None = None) -> int: ...
