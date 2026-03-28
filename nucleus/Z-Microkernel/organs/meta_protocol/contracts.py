# ---
# domain: Z-Microkernel
# layer: kernel
# status: active
# ---
"""Thin shim — canonical meta-protocol facade for synapse worker contracts."""

from __future__ import annotations

from nucleus.Z_Spore.interfaces.synapse import AgentCard as AgentCard
from nucleus.Z_Spore.interfaces.synapse import ISynapseWorker as ISynapseWorker
from nucleus.Z_Spore.interfaces.synapse import MessageEnvelope as MessageEnvelope
from nucleus.Z_Spore.interfaces.synapse import Receipt as Receipt

__all__ = ["AgentCard", "ISynapseWorker", "MessageEnvelope", "Receipt"]
