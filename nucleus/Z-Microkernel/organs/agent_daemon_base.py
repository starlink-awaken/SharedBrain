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
# Agent Daemon Base ≡ Daemon
# 内涵 ≝ {Agent, Daemon, Base}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, AgentDaemonBase)}
# 功能 ⊢ {Agent_Daemon, Daemon_Base, Base_Init}
# =============================================================================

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
