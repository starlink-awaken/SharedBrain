from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
from organs.D_Execution.organs.intent_particle import IntentParticle as IntentParticle
from organs.D_Execution.organs.intent_particle import MetabolicStage as MetabolicStage

class MetabolicMonitor(BaseMembrane):
    energy_ledger: Incomplete
    def __init__(self, energy_ledger) -> None: ...
    def settle(self, particle: IntentParticle) -> bool: ...
    def validate_internal_state(self) -> bool: ...
