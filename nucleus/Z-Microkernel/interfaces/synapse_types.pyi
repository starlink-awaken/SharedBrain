"""Synapse types facade re-export from nucleus.Z_Spore.interfaces."""
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from nucleus.Z_Spore.interfaces.synapse import AgentCard as AgentCard
    from nucleus.Z_Spore.interfaces.synapse import ISynapseWorker as ISynapseWorker
    from nucleus.Z_Spore.interfaces.synapse import MessageEnvelope as MessageEnvelope
    from nucleus.Z_Spore.interfaces.synapse import Receipt as Receipt

__all__ = ["AgentCard", "ISynapseWorker", "MessageEnvelope", "Receipt"]
