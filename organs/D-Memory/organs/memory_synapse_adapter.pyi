from typing import Any

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
from nucleus.Z_Spore.interfaces.synapse import AgentCard, ISynapseWorker, Receipt
from nucleus.Z_Spore.interfaces.synapse import MessageEnvelope as MessageEnvelope

from .holo_memory import HoloMemory as HoloMemory

BaseMembrane = object

class MemorySynapseAdapter(ISynapseWorker, BaseMembrane):
    ADAPTER_ID: str
    COST_CLASS: str
    DEFAULT_EU_BUDGET: float
    def __init__(self, memory: HoloMemory | None = None, eu_budget: float = ...) -> None: ...
    def describe(self) -> AgentCard: ...
    def accept(self, envelope: MessageEnvelope) -> Receipt: ...
    def heartbeat(self) -> dict[str, Any]: ...
    def process(self, envelope: MessageEnvelope) -> dict[str, Any]: ...
