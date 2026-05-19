from __future__ import annotations

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Architect'
Layer: L3-Organs
Summary: "organs package root — B-OS functional domains: D-Execution, D-Memory, D-Economy, D-Immunity, D-Genesis, D-Excretion, D-Gateway"
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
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
# B-OS Organs Package
# Import via canonical underscore paths: organs.D_Execution, organs.D_Memory, etc.
# The hyphen-named directories (D-Execution, D-Memory) are the physical sources;
# D_Execution etc. are symlinks for Python import compatibility.
import importlib
import sys
from pathlib import Path

_legacy_subpackage_roots = [
    Path(__file__).resolve().parent / "D-Memory" / "organs",
]

for _legacy_root in _legacy_subpackage_roots:
    _legacy_root_str = str(_legacy_root)
    if _legacy_root.exists() and _legacy_root_str not in __path__:
        __path__.append(_legacy_root_str)


def __getattr__(name: str):
    """Lazy-load top-level organ subpackages (e.g. D_Execution)."""
    if name.startswith("D_"):
        cached = sys.modules.get(f"{__name__}.{name}")
        if cached is not None:
            globals()[name] = cached
            return cached
        module = importlib.import_module(f"{__name__}.{name}")
        globals()[name] = module
        return module
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
