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
# Intelligent Slo Engine ≡ Engine
# 内涵 ≝ {Intelligent, Slo, Engine}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, IntelligentSloEngine)}
# 功能 ⊢ {Intelligent_Slo, Slo_Engine, Engine_Init}
# =============================================================================

# ---
# domain: D-Monitoring
# layer: organ
# status: active
# ---

"""Compatibility facade for the migrated D-Monitoring intelligent_slo_engine surface."""

from importlib import import_module

_TARGET_MODULE = "organs.D_Monitoring.organs.slos.intelligent_slo_engine"
_PRIVATE_EXPORTS: set[str] = set()


def __getattr__(name: str) -> object:
    if name in _PRIVATE_EXPORTS or not name.startswith("_"):
        return getattr(import_module(_TARGET_MODULE), name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def __dir__() -> list[str]:
    target_module = import_module(_TARGET_MODULE)
    public_names = {name for name in dir(target_module) if not name.startswith("_")}
    return sorted(set(globals()) | public_names)
