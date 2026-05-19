from __future__ import annotations

"""
---
Type: CompatibilityShim
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: L2
Summary: Legacy top-level arbitrator import shim for historical microkernel tests.
Tags:
  - compatibility
  - tests
  - execution
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Arbitrator ≡ Module
# 内涵 ≝ {Arbitrator}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Arbitrator)}
# 功能 ⊢ {Init_Arbitrator, Execute_Arbitrator, Validate_Arbitrator}
# =============================================================================


import importlib


def __getattr__(name: str) -> object:
    if name == "ConflictArbitrator":
        try:
            module = importlib.import_module("organs.D_Execution.organs.arbitrator")
            return module.ConflictArbitrator
        except ImportError:
            raise AttributeError(f"{name} requires organs.D_Execution (not installed)") from None
    raise AttributeError(name)


__all__ = ["ConflictArbitrator"]  # type: ignore[name-defined]  # noqa: F822
