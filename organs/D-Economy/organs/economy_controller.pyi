from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

class EconomyController(BaseMembrane):
    db_path: Incomplete
    def __init__(self, db_path: str | None = None) -> None: ...
    def validate_internal_state(self) -> bool: ...
