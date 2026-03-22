from dataclasses import dataclass

from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

__all__ = ["FederationTransfer", "FederationLedger"]

BaseMembrane = object

@dataclass
class FederationTransfer:
    transfer_id: str
    from_node_id: str
    to_node_id: str
    eu_amount: float
    task_id: str
    timestamp: float

class FederationLedger(BaseMembrane):
    db_path: Incomplete
    def __init__(self, db_path: str = "data/db/core/federation.db") -> None: ...
    def close(self) -> None: ...
    def __del__(self) -> None: ...
    def record_transfer(self, transfer: FederationTransfer) -> None: ...
    def get_balance(self, node_id: str) -> float: ...
    def get_transfers(self, node_id: str | None = None) -> list[FederationTransfer]: ...
    @staticmethod
    def make_transfer(
        from_node_id: str,
        to_node_id: str,
        eu_amount: float,
        task_id: str,
        *,
        transfer_id: str | None = None,
        timestamp: float | None = None,
    ) -> FederationTransfer: ...
