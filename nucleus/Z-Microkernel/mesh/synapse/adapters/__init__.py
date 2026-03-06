"""
---
Type: Module
Status: ACTIVE
Version: 2.0.0
Owner: '@Architect'
Layer: Z-Microkernel
Summary: "Synapse Adapters - ISynapseWorker适配器"
---

Synapse Adapters Module

提供各种Worker的ISynapseWorker适配器实现。
"""

# LLMSynapseAdapter is in this directory
from nucleus.Z_Microkernel.mesh.synapse.adapters.llm_synapse_adapter import LLMSynapseAdapter

# LLMAdapter is in D-Execution organ (symlink is broken)
try:
    # Try symlink first (if it works)
    from nucleus.Z_Microkernel.mesh.synapse.adapters.llm_adapter import LLMAdapter
except ImportError:
    # Fallback to actual location in D-Execution
    try:
        from organs.D_Execution.organs.engine.llm_adapter import LLMAdapter
    except ImportError:
        # Second fallback for different path format
        try:
            from organs.D_Execution.organs.engine.llm_adapter import LLMAdapter
        except ImportError:
            # Third fallback to Z-Spore
            try:
                from nucleus.Z_Spore.engine.llm_adapter import LLMAdapter
            except ImportError:
                LLMAdapter = None  # type: ignore

__all__ = [
    "LLMAdapter",
    "LLMSynapseAdapter",
]
