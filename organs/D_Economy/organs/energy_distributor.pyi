from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

class EnergyDistributor(BaseMembrane):
    ledger: Incomplete
    def __init__(self, ledger: object | None = None) -> None: ...
    def distribute(
        self,
        parent: object,
        children: list[object],
        strategy: str = "POOLING",
        explicit_shares: dict[str, float] | None = None,
    ) -> bool: ...
    def validate_internal_state(self) -> bool: ...
