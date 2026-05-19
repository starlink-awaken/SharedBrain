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
# Harness Config ≡ Module
# 内涵 ≝ {Harness, Config}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, HarnessConfig)}
# 功能 ⊢ {Harness_Config, Init_Harness, Validate_Config}
# =============================================================================

# ---
# domain: D-Execution
# layer: organ
# status: active
# ---

"""Compatibility facade for the migrated D-Harness config surface."""

from importlib import import_module

_TARGET_MODULE = "organs.D_Harness.organs.core.harness_config"
_PRIVATE_EXPORTS = set()
__all__ = ['HarnessConfig']  # noqa: F822


def __getattr__(name: str) -> object:
    if name in _PRIVATE_EXPORTS or not name.startswith("_"):
        return getattr(import_module(_TARGET_MODULE), name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def __dir__() -> list[str]:
    return sorted(set(globals()) | set(__all__))
