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
# Lesson Cache ≡ Module
# 内涵 ≝ {Lesson, Cache}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, LessonCache)}
# 功能 ⊢ {Lesson_Cache, Init_Lesson, Validate_Cache}
# =============================================================================

# ---
# domain: D-Excretion
# layer: organ
# status: active
# ---

"""Compatibility facade for the migrated D-Excretion lesson_cache surface."""

from importlib import import_module

_TARGET_MODULE = "organs.D_Excretion.organs.archiving.lesson_cache"
_PRIVATE_EXPORTS: set[str] = set()


def __getattr__(name: str) -> object:
    if name in _PRIVATE_EXPORTS or not name.startswith("_"):
        return getattr(import_module(_TARGET_MODULE), name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def __dir__() -> list[str]:
    target_module = import_module(_TARGET_MODULE)
    public_names = {name for name in dir(target_module) if not name.startswith("_")}
    return sorted(set(globals()) | public_names)
