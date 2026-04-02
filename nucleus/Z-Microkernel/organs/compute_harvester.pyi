from _typeshed import Incomplete

from nucleus.Z_Microkernel.membrane.base_membrane import BaseMembrane as BaseMembrane
from nucleus.Z_Microkernel.organs.paths import ProjectPaths as ProjectPaths

class ComputeHarvester(BaseMembrane):
    cognitive_db: Incomplete
    cc_switch_db: Incomplete
    antigravity_cfg: Incomplete
    def __init__(self, cognitive_db: str | None = ...) -> None: ...
    def harvest_all(self) -> None: ...
