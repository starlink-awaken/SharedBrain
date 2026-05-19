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
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================

"""
---
Type: Module
Status: ACTIVE
Version: 2.0.0
Owner: '@Architect'
Layer: Z-Microkernel
Summary: "Session Management - 会话管理"
---

Session Management Module

提供会话管理、快照管理和工作空间管理。
"""

from nucleus.Z_Microkernel.infrastructure.session.session_manager import SessionManager
from nucleus.Z_Microkernel.infrastructure.session.snapshot_manager import SnapshotManager
from nucleus.Z_Microkernel.infrastructure.session.workspace_manager import WorkspaceManager

__all__ = [
    "SessionManager",
    "SnapshotManager",
    "WorkspaceManager",
]
