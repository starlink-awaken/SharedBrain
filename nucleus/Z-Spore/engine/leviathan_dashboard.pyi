from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane as BaseMembrane
from nucleus.Z_Microkernel.organs.paths import ProjectPaths as ProjectPaths

class BaseMembrane:
    def __init__(self, *args, **kwargs) -> None: ...

class LeviathanDashboard(BaseMembrane):
    root: Incomplete
    registry_db: Incomplete
    cognitive_db: Incomplete
    session_db: Incomplete
    economy_db: Incomplete
    execution_db: Incomplete
    def __init__(self, root_dir=None) -> None: ...
    def render(self) -> None: ...
