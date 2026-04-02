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

from __future__ import annotations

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
