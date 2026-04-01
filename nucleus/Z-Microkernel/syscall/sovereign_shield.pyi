from collections.abc import Callable as Callable
from typing import Any

from _typeshed import Incomplete

from nucleus.Z_Microkernel.organs.sovereign_shield.rule_interceptor import (
    interceptor_instance as interceptor_instance,
)
from nucleus.Z_Spore.interfaces import IOrgan as IOrgan

RuleInterceptor: Incomplete

class SovereignShield(IOrgan):
    metadata_path: str
    organ_name: str
    organ_id: Incomplete
    status: str
    interceptor: Incomplete
    def __init__(self, config: dict[str, Any] | None = None) -> None: ...
    def initialize(self) -> None: ...
    def shutdown(self) -> None: ...
    def intercept(self, action_name: str): ...

def sovereign_audit(action_name: str): ...
def get_sovereign_shield(config: dict[str, Any] | None = None) -> SovereignShield: ...
