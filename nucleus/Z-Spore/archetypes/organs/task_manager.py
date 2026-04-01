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

from nucleus.Z_Spore.engine.task_manager import TM, TaskManager

__all__ = ["TaskManager", "TM"]
