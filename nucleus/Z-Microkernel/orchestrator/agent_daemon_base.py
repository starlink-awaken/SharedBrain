# ---
# domain: Z-Microkernel
# layer: orchestrator
# status: active
# ---
"""Re-export shim — canonical implementation lives in Z-Spore (genome layer).

ARCH-04: Base classes belong in the genome layer (Z-Spore).  This file
re-exports AgentDaemonBase so existing nucleus.Z_Microkernel.orchestrator
import paths continue to work without modification.
"""

from __future__ import annotations

from nucleus.Z_Spore.engine.agent_daemon_base import AgentDaemonBase  # noqa: F401

__all__ = ["AgentDaemonBase"]
