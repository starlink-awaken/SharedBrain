from __future__ import annotations

"""
---
Type: Framework
Status: ACTIVE
Version: 1.0.0
Owner: '@Codex'
Authority: AGENTS.md
Layer: L2
Summary: 'Thin archetype shim for the canonical Z-Spore agent daemon base'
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


from nucleus.Z_Spore.engine.agent_daemon_base import AgentDaemonBase

__all__ = ["AgentDaemonBase"]
