from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

BOS_ROOT: Incomplete
DB_PATH: Incomplete

class MessageJanitor(BaseMembrane):
    interval: Incomplete
    running: bool
    def __init__(self, interval_seconds: int = 60) -> None: ...
    def start(self) -> None: ...
    def stop(self) -> None: ...
    def cleanup(self) -> None: ...
