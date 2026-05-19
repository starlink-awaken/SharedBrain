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
Summary: "Task Orchestrator - 任务编排与调度"
---

Task Orchestrator Module

提供Agent任务调度、执行引擎和生命周期管理。
这是微内核三大能力之一。
"""

from nucleus.Z_Microkernel.orchestrator.agent_daemon_base import AgentDaemonBase
from nucleus.Z_Microkernel.orchestrator.role_execution_engine import RoleExecutionEngine

__all__ = [
    "AgentDaemonBase",
    "RoleExecutionEngine",
]
