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


from importlib import import_module
from typing import Any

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
Summary: "Worker Implementations - Worker具体实现"
---

Worker Implementations Module

提供各种Agent Worker的具体实现。
"""

_WORKER_EXPORTS: dict[str, tuple[str, str]] = {
    "CopilotWorker": (
        "nucleus.Z_Microkernel.orchestrator.workers.copilot_worker",
        "CopilotWorker",
    ),
    "GeminiWorker": (
        "nucleus.Z_Microkernel.orchestrator.workers.gemini_worker",
        "GeminiWorker",
    ),
    "OpenCodeWorker": (
        "nucleus.Z_Microkernel.orchestrator.workers.opencode_worker",
        "OpenCodeWorker",
    ),
    "KiroAdapter": (
        "nucleus.Z_Microkernel.orchestrator.workers.kiro_adapter",
        "KiroAdapter",
    ),
}


def _load_worker_export(name: str) -> Any:
    module_path, attr_name = _WORKER_EXPORTS[name]

    try:
        module = import_module(module_path)
    except ImportError as exc:
        raise ImportError(
            f"{name} is a legacy compatibility export from {module_path}, "
            "but the canonical target could not be imported."
        ) from exc

    export = getattr(module, attr_name)
    globals()[name] = export
    return export


def __getattr__(name: str) -> Any:
    if name in _WORKER_EXPORTS:
        return _load_worker_export(name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

__all__ = [
    "CopilotWorker",
    "GeminiWorker",
    "OpenCodeWorker",
    "KiroAdapter",
]
