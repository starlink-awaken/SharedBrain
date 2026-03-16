from typing import Any

from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

class CapabilityMatcher(BaseMembrane):
    role_manager: Incomplete
    def __init__(self, role_manager: Any) -> None: ...
    def match(self, particle) -> Any | None: ...
    def validate_internal_state(self) -> bool: ...
