from _typeshed import Incomplete

from nucleus.Z_Spore.interfaces.swarm import TaskResult as TaskResult
from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

class QualityJudge(BaseMembrane):
    EU_L1: float
    EU_L2: float
    EU_L3: float
    W_L1: float
    W_L2: float
    W_L3: float
    def __init__(self) -> None: ...
    def judge(self, result: TaskResult, eu_budget: float) -> float: ...
    def eu_consumed(self) -> float: ...
    def validate_internal_state(self) -> bool: ...

Judge: Incomplete
