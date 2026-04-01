from dataclasses import dataclass, field
from typing import Any

from _typeshed import Incomplete

from nucleus.Z_Microkernel.organs.meta_protocol.service import (
    MetaProtocolService as MetaProtocolService,
)
from nucleus.Z_Spore.interfaces import AgentCard as _BaseAgentCard
from nucleus.Z_Spore.interfaces import ISynapseWorker as ISynapseWorker
from nucleus.Z_Spore.interfaces import MessageEnvelope as MessageEnvelope
from nucleus.Z_Spore.interfaces import Receipt as _BaseReceipt

@dataclass
class AgentCard(_BaseAgentCard):
    agent_id: str = ...
    agent_name: str = ...
    version: str = ...
    metadata: dict = field(default_factory=dict)

@dataclass
class Receipt(_BaseReceipt):
    receipt_id: str = ...
    result: Any = ...
    error: str | None = ...
    metadata: dict = field(default_factory=dict)

class MetaProtocolWorker(ISynapseWorker):
    service: Incomplete
    config: Incomplete
    def __init__(self) -> None: ...
    def describe(self) -> AgentCard: ...
    def accept(self, envelope: MessageEnvelope) -> Receipt: ...
    def heartbeat(self) -> dict[str, Any]: ...
