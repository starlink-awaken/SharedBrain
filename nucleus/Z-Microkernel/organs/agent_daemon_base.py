"""
---
Type: Backward Compatibility Shim
Status: ACTIVE
Version: 2.0.0
Owner: '@Architect'
Layer: Z-Microkernel
Summary: 'Backward compatibility re-export for AgentDaemonBase'
---

Backward compatibility shim for AgentDaemonBase.
New code should import from: nucleus.Z_Microkernel.orchestrator.agent_daemon_base
"""

from nucleus.Z_Microkernel.orchestrator.agent_daemon_base import AgentDaemonBase

__all__ = [
    "AgentDaemonBase",
]
