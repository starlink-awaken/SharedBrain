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


from nucleus.Z_Spore.engine.agent_daemon_base import AgentDaemonBase  # noqa: F401

__all__ = ["AgentDaemonBase"]
