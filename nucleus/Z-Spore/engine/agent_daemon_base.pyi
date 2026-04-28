import abc
from typing import Any

from _typeshed import Incomplete

from nucleus.Z_Spore.interfaces.synapse import AgentCard as SynapseAgentCard
from nucleus.Z_Spore.interfaces.synapse import ISynapseWorker, MessageEnvelope, Receipt

__all__ = ["AgentDaemonBase"]

ISynapseWorker = object

class AgentDaemonBase(ISynapseWorker, metaclass=abc.ABCMeta):
    agent_id: Incomplete
    persona: Incomplete
    capabilities: Incomplete
    heartbeat_interval: Incomplete
    poll_interval: Incomplete
    instance_id: str | None
    running: bool
    current_load: int
    current_eu: float
    root: Incomplete
    def __init__(
        self,
        agent_id: str,
        persona: str,
        capabilities: list[str],
        heartbeat_interval: float = 10.0,
        poll_interval: float = 2.0,
        instance_id: str | None = None,
    ) -> None: ...
    @abc.abstractmethod
    def process_task(self, task_payload: dict[str, Any]) -> dict[str, Any]: ...
    def describe(self) -> SynapseAgentCard: ...
    def accept(self, envelope: MessageEnvelope) -> Receipt | None: ...
    def heartbeat(self) -> dict[str, Any]: ...
    def send_handover(self, target: str, summary: str, content: Any, phase: int = 4) -> Any: ...
    def run(self) -> None: ...
