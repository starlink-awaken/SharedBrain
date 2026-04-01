from _typeshed import Incomplete

from .health_trigger import HealthThresholdTrigger as HealthThresholdTrigger

class SelfHealer:
    trigger: Incomplete
    def __init__(self, trigger: HealthThresholdTrigger) -> None: ...
    async def heal(self, score: float, context: dict[str, object]) -> None: ...
