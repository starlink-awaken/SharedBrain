from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Agent Daemon Base ≡ Daemon
# 内涵 ≝ {Agent, Daemon, Base}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, AgentDaemonBase)}
# 功能 ⊢ {Agent_Daemon, Daemon_Base, Base_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: engine
# status: active
# ---
"""Re-export shim — canonical implementation lives in Z-Spore (genome layer).

ARCH-04: Base classes belong in the genome layer (Z-Spore).  This file
re-exports AgentDaemonBase so existing organs.D_Execution.organs.engine
import paths continue to work without modification.
"""


# Use SporeGateway for architecture-compliant access to Z-Spore components
try:
    from nucleus.Z_Microkernel.gateways import get_spore_gateway

    _spore = get_spore_gateway()
    # Check if component is available before trying to get it
    if "agent_daemon_base" in _spore.list_available():
        AgentDaemonBase = _spore.get_component("agent_daemon_base")
    else:
        # Fallback to direct import if not available via gateway
        from nucleus.Z_Spore.engine.agent_daemon_base import AgentDaemonBase
except (ImportError, AttributeError, ValueError):
    # Final fallback to direct import
    from nucleus.Z_Spore.engine.agent_daemon_base import AgentDaemonBase

__all__ = ["AgentDaemonBase"]
