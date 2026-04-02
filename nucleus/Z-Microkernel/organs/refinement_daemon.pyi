from typing import Any

from _typeshed import Incomplete

from nucleus.Z_Microkernel.membrane.base_membrane import BaseMembrane as BaseMembrane

class RefinementDaemon(BaseMembrane):
    root: Incomplete
    def __init__(self) -> None: ...
    def run_auto_distill(self, task_report: Any) -> Any: ...

Daemon: Incomplete
