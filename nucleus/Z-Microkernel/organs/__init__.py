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

# Backward compatibility imports - Gateway components
# Wrapped in try/except to break the circular import:
#   organs/__init__ -> gateways/base_membrane -> organs/paths -> organs/__init__
try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
    from nucleus.Z_Microkernel.gateways.cognitive_gateway import CognitiveGateway
    from nucleus.Z_Microkernel.gateways.membrane_gateway import MembraneGateway
except ImportError:
    BaseMembrane = None  # type: ignore
    CognitiveGateway = None  # type: ignore
    MembraneGateway = None  # type: ignore
try:
    from nucleus.Z_Microkernel.mesh.discovery.node_registry import NodeRegistry
except ImportError:
    NodeRegistry = None  # type: ignore

# bos_agent_router_bridge is a module with functions, not a class - import the module itself
try:
    from nucleus.Z_Microkernel.mesh.protocols import bos_agent_router_bridge as BOSAgentRouterBridge
    from nucleus.Z_Microkernel.mesh.synapse.adapters.llm_synapse_adapter import LLMSynapseAdapter
except ImportError:
    BOSAgentRouterBridge = None  # type: ignore
    LLMSynapseAdapter = None  # type: ignore

# Backward compatibility imports - Mesh components
try:
    from nucleus.Z_Microkernel.mesh.synapse.registry import SynapseRegistry
    from nucleus.Z_Microkernel.mesh.synapse.router import SynapseRouter
except ImportError:
    SynapseRegistry = None  # type: ignore
    SynapseRouter = None  # type: ignore

# A2AProtocol is in Z-Spore/D-Execution, import from protocols module which handles it
try:
    from nucleus.Z_Microkernel.mesh.protocols import A2AProtocol
except ImportError:
    A2AProtocol = None  # type: ignore

# CapabilityRegistry is in Z-Spore, import from discovery module which handles it
try:
    from nucleus.Z_Microkernel.mesh.discovery import CapabilityRegistry
except ImportError:
    CapabilityRegistry = None  # type: ignore

# CognitiveBus is in D-Execution, import from bus module which handles it
try:
    from nucleus.Z_Microkernel.mesh.bus import CognitiveBus
except ImportError:
    CognitiveBus = None  # type: ignore

# LLMAdapter is in D-Execution organ (symlink is broken)
try:
    from nucleus.Z_Microkernel.mesh.synapse.adapters import LLMAdapter
except ImportError:
    LLMAdapter = None  # type: ignore

# SynapseHub is in D-Execution organ, not in Z-Microkernel
try:
    from organs.D_Execution.organs.engine.synapse_hub import SynapseHub
except ImportError:
    # Fallback for different path formats
    try:
        from organs.D_Execution.organs.engine.synapse_hub import SynapseHub
    except ImportError:
        SynapseHub = None  # type: ignore

# Backward compatibility imports - Orchestrator components
from nucleus.Z_Microkernel.orchestrator.agent_daemon_base import AgentDaemonBase
from nucleus.Z_Microkernel.orchestrator.role_execution_engine import RoleExecutionEngine

# Lifecycle imports - bootloader is a symlink that may be broken
try:
    from nucleus.Z_Microkernel.orchestrator.lifecycle import Bootloader
except ImportError:
    Bootloader = None  # type: ignore

try:
    from nucleus.Z_Microkernel.orchestrator.lifecycle import MetabolicWatchdog
except ImportError:
    MetabolicWatchdog = None  # type: ignore

# Worker imports - these are symlinks that may be broken
try:
    from nucleus.Z_Microkernel.orchestrator.workers import CopilotWorker
except ImportError:
    CopilotWorker = None  # type: ignore

try:
    from nucleus.Z_Microkernel.orchestrator.workers import GeminiWorker
except ImportError:
    GeminiWorker = None  # type: ignore

try:
    from nucleus.Z_Microkernel.orchestrator.workers import OpenCodeWorker
except ImportError:
    OpenCodeWorker = None  # type: ignore

try:
    from nucleus.Z_Microkernel.orchestrator.workers import KiroAdapter
except ImportError:
    KiroAdapter = None  # type: ignore

# Backward compatibility imports - Infrastructure components
try:
    from nucleus.Z_Microkernel.infrastructure.config import EnvResolver
except ImportError:
    EnvResolver = None  # type: ignore

__all__ = [
    # Gateway components
    "BaseMembrane",
    "CognitiveGateway",
    "MembraneGateway",
    # Mesh components
    "SynapseRegistry",
    "SynapseRouter",
    "SynapseHub",
    "LLMAdapter",
    "LLMSynapseAdapter",
    "CognitiveBus",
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
    "KiroAdapter",
    "Bootloader",
    "MetabolicWatchdog",
    # Infrastructure components
    "EnvResolver",
]
