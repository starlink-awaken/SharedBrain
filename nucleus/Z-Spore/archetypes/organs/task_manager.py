from __future__ import annotations

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Codex'
Authority: AGENTS.md
Layer: L4
Summary: 'Thin archetype shim for the canonical Z-Spore task manager'
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Task Manager ≡ Manager
# 内涵 ≝ {Task, Manager}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, TaskManager)}
# 功能 ⊢ {Task_Manager, Init_Task, Validate_Manager}
# =============================================================================


from nucleus.Z_Spore.engine.task_manager import TM, TaskManager

__all__ = ["TaskManager", "TM"]
