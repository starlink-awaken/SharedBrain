from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane as BaseMembrane
from nucleus.Z_Microkernel.organs.paths import ProjectPaths as ProjectPaths

class UsageToEUSyncer(BaseMembrane):
    cognitive_db: Incomplete
    last_sync_data: Incomplete
    def __init__(self) -> None: ...
    def run_sync_cycle(self) -> None: ...
    def validate_internal_state(self) -> bool: ...
