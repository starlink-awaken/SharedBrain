from _typeshed import Incomplete

from .fact_graph import get_graph as get_graph

class DecayModel:
    halflife: Incomplete
    def __init__(self, half_life_days: float = 7.0) -> None: ...
    def calculate_current_importance(
        self, initial_importance: float, elapsed_seconds: float, access_count: int
    ) -> float: ...

class ActiveConsolidator:
    graph: Incomplete
    decay_model: Incomplete
    consolidation_threshold: float
    forget_threshold: float
    def __init__(self, graph: object | None = None) -> None: ...
    def scan_and_process(self) -> dict[str, int]: ...

global_consolidator: Incomplete
