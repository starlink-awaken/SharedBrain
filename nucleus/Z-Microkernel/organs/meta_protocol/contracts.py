from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Contracts ≡ Module
# 内涵 ≝ {Contracts}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Contracts)}
# 功能 ⊢ {Init_Contracts, Execute_Contracts, Validate_Contracts}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: kernel
# status: active
# ---
"""Thin shim — canonical meta-protocol facade for synapse worker contracts."""


from nucleus.Z_Spore.interfaces.synapse import AgentCard as AgentCard
from nucleus.Z_Spore.interfaces.synapse import ISynapseWorker as ISynapseWorker
from nucleus.Z_Spore.interfaces.synapse import MessageEnvelope as MessageEnvelope
from nucleus.Z_Spore.interfaces.synapse import Receipt as Receipt

__all__ = ["AgentCard", "ISynapseWorker", "MessageEnvelope", "Receipt"]
