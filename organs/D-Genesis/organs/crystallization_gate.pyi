from _typeshed import Incomplete

from nucleus.Z_Spore.interfaces.swarm import CrystalProposal, ICrystallizationEngine
from nucleus.Z_Spore.interfaces.swarm import WorkerBundle as WorkerBundle
from organs.D_Genesis.organs.archetype_writer import ArchetypeWriter as ArchetypeWriter
from organs.D_Genesis.organs.archetype_writer import Writer as Writer
from organs.D_Genesis.organs.performance_scorer import FAST_TRACK_THRESHOLD as FAST_TRACK_THRESHOLD
from organs.D_Genesis.organs.performance_scorer import PerformanceScorer as PerformanceScorer
from organs.D_Genesis.organs.performance_scorer import Scorer as Scorer

BaseMembrane = object

class CrystallizationGate(ICrystallizationEngine):
    def __init__(
        self, scorer: PerformanceScorer | None = None, writer: ArchetypeWriter | None = None
    ) -> None: ...
    def evaluate(self, bundle: WorkerBundle) -> float: ...
    def propose(self, bundle: WorkerBundle) -> CrystalProposal: ...
    def commit(self, proposal: CrystalProposal) -> bool: ...
    def commit_with_bundle(self, proposal: CrystalProposal, bundle: WorkerBundle) -> bool: ...
    def validate_internal_state(self) -> bool: ...

Gate: Incomplete
