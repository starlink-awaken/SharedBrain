from typing import Any

from _typeshed import Incomplete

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

class KnowledgeFirstOperation(ICognitiveOperation):
    memory_api: Incomplete
    def __init__(self, config: Any, memory_api: Any = None) -> None: ...
    def validate_input(
        self, query: str, knowledge_sources: list[str] | None, context: dict
    ) -> bool: ...
    def execute(
        self, query: str, knowledge_sources: list[str] | None, context: dict
    ) -> CognitiveResult: ...
