from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

logger: Incomplete
BOS_ROOT: Incomplete
DB_PATH: Incomplete

class DistributedMessageJanitor(BaseMembrane):
    LEADER_LOCK_ID: int
    LEADER_HEARTBEAT_INTERVAL: int
    LEADER_TIMEOUT: int
    interval: Incomplete
    leader_lease: Incomplete
    running: bool
    stats: Incomplete
    def __init__(self, interval_seconds: int = 60, leader_lease_seconds: int = 60) -> None: ...
    def start(self) -> None: ...
    def stop(self) -> None: ...
    def get_status(self) -> dict: ...

def start_message_janitor(interval_seconds: int = 60) -> DistributedMessageJanitor: ...
