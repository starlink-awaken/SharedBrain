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
# Slo Recorder ≡ Module
# 内涵 ≝ {Slo, Recorder}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, SloRecorder)}
# 功能 ⊢ {Slo_Recorder, Init_Slo, Validate_Recorder}
# =============================================================================

# ---
# domain: D-Monitoring
# layer: organ
# status: active
# ---

"""Compatibility facade for the migrated D-Monitoring SLO recorder surface."""

from importlib import import_module
from typing import TYPE_CHECKING

_TARGET_MODULE = "organs.D_Monitoring.organs.slos.slo_recorder"
_PRIVATE_EXPORTS: set[str] = set()

if TYPE_CHECKING:
    from organs.D_Monitoring.organs.slos.slo_recorder import SLORecorder, SLOStatus

__all__ = [
    "SLORecorder",
    "SLOStatus",
]


def __getattr__(name: str) -> object:
    if name in _PRIVATE_EXPORTS or not name.startswith("_"):
        return getattr(import_module(_TARGET_MODULE), name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def __dir__() -> list[str]:
    return sorted(set(globals()) | set(__all__))
