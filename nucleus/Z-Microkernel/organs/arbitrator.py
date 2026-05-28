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


from nucleus.Z_Microkernel.interfaces.domain_registry import DomainRegistry


def __getattr__(name: str) -> object:
    if name == "ConflictArbitrator":
        # 通过 DomainRegistry 查找，而非直接 import organs
        symbol = DomainRegistry.get_symbol("ConflictArbitrator")
        if symbol is not None:
            return symbol
        raise AttributeError(
            "ConflictArbitrator requires D-Execution to register it via "
            "DomainRegistry.register_symbol('ConflictArbitrator', ...)"
        ) from None
    raise AttributeError(name)


__all__ = ["ConflictArbitrator"]  # type: ignore[name-defined]  # noqa: F822
