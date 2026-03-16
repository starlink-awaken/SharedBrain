from typing import Any

from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

BaseMembrane = object

class EgoEngine(BaseMembrane):
    last_spark_time: float
    cooldown_s: float
    is_active: bool
    def __init__(self) -> None: ...
    def compute_intervention_weight(self, state: dict[str, Any] | None = None) -> float: ...
    async def spark(self, force: bool = False, injected_state: dict = None) -> dict[str, Any]: ...

ego_engine: Incomplete
