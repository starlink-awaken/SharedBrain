"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
---
"""

from __future__ import annotations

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

# All worker files are symlinks that may be broken - handle gracefully
try:
    from nucleus.Z_Microkernel.orchestrator.workers.copilot_worker import CopilotWorker
except ImportError:
    CopilotWorker = None  # type: ignore

try:
    from nucleus.Z_Microkernel.orchestrator.workers.gemini_worker import GeminiWorker
except ImportError:
    GeminiWorker = None  # type: ignore

try:
    from nucleus.Z_Microkernel.orchestrator.workers.opencode_worker import OpenCodeWorker
except ImportError:
    OpenCodeWorker = None  # type: ignore

try:
    from nucleus.Z_Microkernel.orchestrator.workers.kiro_adapter import KiroAdapter
except ImportError:
    KiroAdapter = None  # type: ignore

__all__ = [
    "CopilotWorker",
    "GeminiWorker",
    "OpenCodeWorker",
    "KiroAdapter",
]
