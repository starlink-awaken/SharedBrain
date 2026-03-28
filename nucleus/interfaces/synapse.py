"""Facade: Re-export from Z-Spore interfaces (TD-023 migration)."""
from nucleus.Z_Spore.interfaces.synapse import (  # noqa: F401
    ISynapseWorker,
    AgentCard,
    MessageEnvelope,
    Receipt,
    VALID_TYPES,
)

