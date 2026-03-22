from _typeshed import Incomplete

from nucleus.Z_Microkernel.membrane.base_membrane import BaseMembrane

class MembraneGateway(BaseMembrane):
    subscribers: Incomplete
    def __init__(self) -> None: ...
    def call(self, uri, interface_name=None, **kwargs): ...
    def publish(self, event_type, payload) -> None: ...

Gateway: Incomplete
