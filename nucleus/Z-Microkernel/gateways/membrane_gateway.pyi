from typing import Any

from _typeshed import Incomplete

from nucleus.Z_Microkernel.membrane.base_membrane import BaseMembrane

class MembraneGateway(BaseMembrane):
    subscribers: Incomplete
    def __init__(self) -> None: ...
    def call(self, uri: str, interface_name: str | None = None, **kwargs: Any) -> Any: ...
    def publish(self, event_type: str, payload: Any) -> None: ...

Gateway: Incomplete
