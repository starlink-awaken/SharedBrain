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
Summary: "Syscall Gateway - 系统调用权限门防"
---

Syscall Gateway Module

提供统一的系统调用入口和权限控制。
"""

from nucleus.Z_Microkernel.syscall.durable_message_bridge import DurableMessageBridge
from nucleus.Z_Microkernel.syscall.role_policy_gate import (
    RolePolicyDecision,
    RolePolicyGate,
)
from nucleus.Z_Microkernel.syscall.security_manager import SecurityManager
from nucleus.Z_Microkernel.syscall.sovereign_shield import SovereignShield
from nucleus.Z_Microkernel.syscall.trace_context import (
    TraceContext,
    child_span,
    from_header,
    get_current_trace,
    new_trace,
    set_current_trace,
    trace_header,
)

__all__ = [
    "DurableMessageBridge",
    "RolePolicyDecision",
    "RolePolicyGate",
    "SecurityManager",
    "SovereignShield",
    "TraceContext",
    "child_span",
    "from_header",
    "get_current_trace",
    "new_trace",
    "set_current_trace",
    "trace_header",
]
