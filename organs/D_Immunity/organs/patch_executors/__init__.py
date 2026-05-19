from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================

"""
---
Type: Organ
Layer: L3
Domain: D-Immunity
Status: ACTIVE
Updated: "2026-04-02"
Summary: Patch executors for FederationHealer - actually execute healing patches
---

Patch Executors - 补丁执行器

将 FederationHealer 生成的补丁实际执行到系统中。
支持配置更新、进程重启、组件隔离等操作。
"""


from .base import BackupResult, ExecuteResult, PatchExecutor, RollbackResult
from .config_executor import ConfigExecutor
from .process_executor import ProcessExecutor
from .quarantine_executor import QuarantineExecutor

__all__ = [
    "PatchExecutor",
    "BackupResult",
    "ExecuteResult",
    "RollbackResult",
    "ConfigExecutor",
    "ProcessExecutor",
    "QuarantineExecutor",
]
