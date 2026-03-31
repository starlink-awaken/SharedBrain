from _typeshed import Incomplete

from nucleus.Z_Spore.interfaces.swarm import WorkerBundle as WorkerBundle
from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

CRYSTAL_THRESHOLD: float
FAST_TRACK_THRESHOLD: float
MIN_TASKS: int
EU_BASELINE: float

class PerformanceScorer(BaseMembrane):
    W_C: float
    W_E: float
    W_Q: float
    def __init__(self) -> None: ...
    def score(self, bundle: WorkerBundle) -> float: ...
    def meets_threshold(self, bundle: WorkerBundle) -> bool: ...
    def is_fast_track(self, bundle: WorkerBundle) -> bool: ...
    def validate_internal_state(self) -> bool: ...

Scorer: Incomplete
