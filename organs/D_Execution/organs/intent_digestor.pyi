from _typeshed import Incomplete

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
from organs.D_Execution.organs.intent_particle import IntentParticle as IntentParticle
from organs.D_Execution.organs.intent_particle import MetabolicStage as MetabolicStage
from organs.D_Execution.organs.intent_particle import VisionParticle as VisionParticle

MetaEvolveEngine: Incomplete
MetabolicLock: Incomplete
EnergyDistributor: Incomplete
EnergyLedger: Incomplete

class IntentDigestor(BaseMembrane):
    db_path: Incomplete
    gateway: Incomplete
    lock: Incomplete
    energy_distributor: Incomplete
    energy_ledger: object | None
    def __init__(self, db_path: str = ...) -> None: ...
    def ingest(self, raw_intent: str, context: dict | None = None) -> IntentParticle: ...
    def digest(
        self, root_particle: IntentParticle, use_llm: bool = False
    ) -> list[IntentParticle]: ...
    def fail_particle(self, p_id: str, reason: str) -> None: ...
    def validate_internal_state(self) -> bool: ...

Digestor: Incomplete
