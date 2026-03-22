import abc
from abc import abstractmethod
from dataclasses import dataclass

from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

@dataclass
class SynapseResult:
    success: bool
    stdout: str
    stderr: str
    exit_code: int
    eu_consumed: float
    duration_ms: float
    audit_id: str = ...

class SynapseDriver(BaseMembrane, metaclass=abc.ABCMeta):
    tool_id: Incomplete
    eu_per_call: Incomplete
    def __init__(self, tool_id: str, eu_per_call: float = 0.5) -> None: ...
    def execute(
        self, command: list[str], stdin_data: str = None, timeout: int = 300
    ) -> SynapseResult: ...
    @abstractmethod
    def validate_internal_state(self) -> bool: ...
