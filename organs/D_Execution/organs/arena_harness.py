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
# Arena Harness ≡ Module
# 内涵 ≝ {Arena, Harness}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, ArenaHarness)}
# 功能 ⊢ {Arena_Harness, Init_Arena, Validate_Harness}
# =============================================================================

# ---
# domain: D-Execution
# layer: organ
# status: active
# ---

"""Compatibility facade for the migrated D-Harness arena surface."""

from importlib import import_module

_TARGET_MODULE = "organs.D_Harness.organs.arena.arena_harness"

__all__ = [  # noqa: F822
    "Arena",
    "BenchmarkResult",
    "Scenario",
    "ScenarioResult",
    "make_standard_scenarios",
]


def __getattr__(name: str) -> object:
    if name.startswith("_"):
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    return getattr(import_module(_TARGET_MODULE), name)


def __dir__() -> list[str]:
    return sorted(set(globals()) | set(__all__))
