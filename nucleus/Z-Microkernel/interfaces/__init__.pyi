"""Z-Microkernel interfaces facade — re-export from nucleus.interfaces."""
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from nucleus.interfaces import IOrgan as IOrgan
    from nucleus.interfaces import ISecurity as ISecurity
    from nucleus.interfaces.synapse import AgentCard as AgentCard
    from nucleus.interfaces.synapse import ISynapseWorker as ISynapseWorker
    from nucleus.interfaces.synapse import MessageEnvelope as MessageEnvelope
    from nucleus.interfaces.synapse import Receipt as Receipt

__all__ = ["IOrgan", "ISecurity", "AgentCard", "ISynapseWorker", "MessageEnvelope", "Receipt"]
