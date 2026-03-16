from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane as BaseMembrane

class BaseMembrane:
    def __init__(self, *args, **kwargs) -> None: ...

class MembraneGateway(BaseMembrane):
    subscribers: Incomplete
    def __init__(self) -> None: ...
    def call(self, uri, interface_name=None, **kwargs): ...
    def publish(self, event_type, payload) -> None: ...

Gateway: Incomplete
