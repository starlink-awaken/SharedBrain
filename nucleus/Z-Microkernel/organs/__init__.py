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


from importlib import import_module
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from nucleus.Z_Microkernel.organs.base_membrane import (
        BaseMembrane as _CanonicalBaseMembrane,  # noqa: F401
    )

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 2.0.0
Owner: '@Architect'
Layer: Z-Microkernel
Summary: 'Z-Microkernel Organs - Backward Compatibility Layer'
---

Z-Microkernel Organs

This module provides backward compatibility imports for relocated components.
New code should import from the new locations:
- nucleus.Z_Microkernel.gateways.*
- nucleus.Z_Microkernel.mesh.*
- nucleus.Z_Microkernel.orchestrator.*
- nucleus.Z_Microkernel.infrastructure.*
- nucleus.Z_Microkernel.utilities.*
"""

_LEGACY_EXPORTS: dict[str, tuple[str, str | None]] = {
    # Gateway components
    "BaseMembrane": ("nucleus.Z_Microkernel.organs.base_membrane", "BaseMembrane"),
    "CognitiveGateway": ("nucleus.Z_Microkernel.gateways.cognitive_gateway", "CognitiveGateway"),
    "MembraneGateway": ("nucleus.Z_Microkernel.gateways.membrane_gateway", "MembraneGateway"),
    # Mesh components
    "NodeRegistry": ("nucleus.Z_Microkernel.mesh.discovery.node_registry", "NodeRegistry"),
    "BOSAgentRouterBridge": (
        "nucleus.Z_Microkernel.mesh.protocols.bos_agent_router_bridge",
        None,
    ),
    "LLMSynapseAdapter": (
        "nucleus.Z_Microkernel.mesh.synapse.adapters.llm_synapse_adapter",
        "LLMSynapseAdapter",
    ),
    "SynapseRegistry": ("nucleus.Z_Microkernel.mesh.synapse.registry", "SynapseRegistry"),
    "SynapseRouter": ("nucleus.Z_Microkernel.mesh.synapse.router", "SynapseRouter"),
    "A2AProtocol": ("nucleus.Z_Microkernel.mesh.protocols", "A2AProtocol"),
    "CapabilityRegistry": ("nucleus.Z_Microkernel.mesh.discovery", "CapabilityRegistry"),
    "LLMAdapter": ("nucleus.Z_Microkernel.mesh.synapse.adapters", "LLMAdapter"),
    # Orchestrator components
    "AgentDaemonBase": (
        "nucleus.Z_Microkernel.orchestrator.agent_daemon_base",
        "AgentDaemonBase",
    ),
    "RoleExecutionEngine": (
        "nucleus.Z_Microkernel.orchestrator.role_execution_engine",
        "RoleExecutionEngine",
    ),
    "MetabolicWatchdog": ("nucleus.Z_Microkernel.orchestrator.lifecycle", "MetabolicWatchdog"),
    "CopilotWorker": (
        "nucleus.Z_Microkernel.orchestrator.workers.copilot_worker",
        "CopilotWorker",
    ),
    "GeminiWorker": (
        "nucleus.Z_Microkernel.orchestrator.workers.gemini_worker",
        "GeminiWorker",
    ),
    "OpenCodeWorker": (
        "nucleus.Z_Microkernel.orchestrator.workers.opencode_worker",
        "OpenCodeWorker",
    ),
}


def _load_legacy_export(name: str) -> Any:
    module_path, attr_name = _LEGACY_EXPORTS[name]

    try:
        module = import_module(module_path)
    except ImportError as exc:
        raise ImportError(
            f"{name} is a legacy compatibility export from {module_path}, "
            "but the canonical target could not be imported."
        ) from exc

    export = module if attr_name is None else getattr(module, attr_name)
    globals()[name] = export
    return export


def __getattr__(name: str) -> Any:
    if name in _LEGACY_EXPORTS:
        return _load_legacy_export(name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

__all__ = [
    # Gateway components
    "BaseMembrane",
    "CognitiveGateway",
    "MembraneGateway",
    # Mesh components
    "SynapseRegistry",
    "SynapseRouter",
    "LLMAdapter",
    "LLMSynapseAdapter",
    "NodeRegistry",
    "CapabilityRegistry",
    "A2AProtocol",
    "BOSAgentRouterBridge",
    # Orchestrator components
    "AgentDaemonBase",
    "RoleExecutionEngine",
    "CopilotWorker",
    "GeminiWorker",
    "OpenCodeWorker",
    "MetabolicWatchdog",
]
