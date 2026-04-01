from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane as BaseMembrane

class BaseMembrane:
    def __init__(self, *args, **kwargs) -> None: ...

class RefinementDaemon(BaseMembrane):
    root: Incomplete
    def __init__(self) -> None: ...
    def run_auto_distill(self, task_report): ...

Daemon: Incomplete
