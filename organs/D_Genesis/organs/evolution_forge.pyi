from typing import Any

from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
from nucleus.Z_Microkernel.organs.traced_decorator import traced as traced
from nucleus.Z_Spore.interfaces.trace_context import TraceContext

logger: Incomplete

class AsyncWriteQueue(BaseMembrane):
    db_path: Incomplete
    q: Incomplete
    worker: Incomplete
    def __init__(self, db_path: str) -> None: ...
    def submit(
        self, msg_id: str, source: str, content: str, consumed_eu: float, roi: float
    ) -> None: ...

class EvolutionForge(BaseMembrane):
    db_path: Incomplete
    roles_dir: Incomplete
    writer_queue: Incomplete
    def __init__(self) -> None: ...
    def evaluate_and_update_roster(
        self,
        msg_id: str,
        source: str,
        content: str,
        consumed_eu: float,
        trace_ctx: TraceContext | None = None,
    ) -> None: ...
    def analyze_and_propose_healing(self, health_score: float, context: dict) -> dict[str, Any]: ...

global_forge: Incomplete
