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
Summary: "Cognitive operations package - 7 core thinking primitives"
---

Cognitive Operations Package

Contains the 7 core cognitive operations that form the meta-protocol:
- op1: Future Lookback
- op2: Multi-Perspective Analysis
- op3: Counterfactual Test
- op4: Close Loop Validation
- op5: Process Audit
- op6: Self Evolution
- op7: Knowledge First
"""

from nucleus.Z_Microkernel.organs.meta_protocol.operations.base import (
    Assumption,
    CognitiveResult,
    ICognitiveOperation,
    OperationContext,
    TransparencyAnnotation,
    UncertaintyInterval,
)

__all__ = [
    "Assumption",
    "CognitiveResult",
    "ICognitiveOperation",
    "OperationContext",
    "TransparencyAnnotation",
    "UncertaintyInterval",
]
