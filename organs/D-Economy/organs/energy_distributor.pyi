from typing import Any

from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

class EnergyDistributor(BaseMembrane):
    ledger: Incomplete
    def __init__(self, ledger=None) -> None: ...
    def distribute(
        self,
        parent: Any,
        children: list[Any],
        strategy: str = "POOLING",
        explicit_shares: dict[str, float] | None = None,
    ) -> bool: ...
    def validate_internal_state(self) -> bool: ...
