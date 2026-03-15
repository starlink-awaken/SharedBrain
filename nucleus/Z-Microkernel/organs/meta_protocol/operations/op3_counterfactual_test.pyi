from nucleus.Z_Microkernel.organs.meta_protocol.operations.base import Assumption as Assumption
from nucleus.Z_Microkernel.organs.meta_protocol.operations.base import (
    CognitiveResult as CognitiveResult,
)
from nucleus.Z_Microkernel.organs.meta_protocol.operations.base import (
    ICognitiveOperation as ICognitiveOperation,
)
from nucleus.Z_Microkernel.organs.meta_protocol.operations.base import (
    TransparencyAnnotation as TransparencyAnnotation,
)
from nucleus.Z_Microkernel.organs.meta_protocol.operations.base import (
    UncertaintyInterval as UncertaintyInterval,
)

class CounterfactualTestOperation(ICognitiveOperation):
    def validate_input(self, decision: str, scenarios: list[str], context: dict) -> bool: ...
    def execute(self, decision: str, scenarios: list[str], context: dict) -> CognitiveResult: ...
