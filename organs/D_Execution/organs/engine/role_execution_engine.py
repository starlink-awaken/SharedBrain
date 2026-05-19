from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 1.1.0
Owner: "@Prime"
Layer: L3
Summary: Compatibility shim that re-exports the canonical RoleExecutionEngine.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Execution_Organ ≡ Role_Execution_Engine
# 内涵 ≝ {Execute, Orchestrate, Synthesize}
# 外延 ≝ {e | e ∈ D-Execution ∧ executes(e, Role_Tasks)}
# 功能 ⊢ {RoleTaskExecution, ContextSynthesis, ResultAggregation}
# =============================================================================
from nucleus.Z_Microkernel.orchestrator.role_execution_engine import (
    ExecutionResult,
    RoleExecutionEngine,
    RoleSession,
    SimpleRoleExecutor,
    get_role_execution_engine,
)

__all__ = [
    "ExecutionResult",
    "RoleExecutionEngine",
    "RoleSession",
    "SimpleRoleExecutor",
    "get_role_execution_engine",
]
