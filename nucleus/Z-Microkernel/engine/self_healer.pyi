from .health_trigger import HealthThresholdTrigger as HealthThresholdTrigger
from _typeshed import Incomplete

class SelfHealer:
    trigger: Incomplete
    def __init__(self, trigger: HealthThresholdTrigger) -> None: ...
    async def heal(self, score: float, context: dict): ...
