"""
---
Type: Module
Status: ACTIVE
Version: 2.0.0
Owner: '@Architect'
Layer: Z-Microkernel
Summary: "Cognitive operations module - Contains base classes and operation implementations"
---

Cognitive Operations
====================

This module contains the seven core cognitive operations (op1-op7) that form
the foundation of the Meta-Protocol Engine's cognitive enhancement capabilities.

Operations:
- op1: future_lookback - Evaluate decisions from future perspectives
- op2: multi_perspective_analysis - Analyze from multiple stakeholder viewpoints
- op3: counterfactual_test - Test robustness across alternative scenarios
- op4: close_loop_validation - Compare predictions vs actual results
- op5: process_audit - Reflect on thinking process quality
- op6: self_evolution - Propose system optimizations
- op7: knowledge_first - Retrieve trusted knowledge before generating content
"""

from nucleus.Z_Microkernel.organs.meta_protocol.operations.base import (
    Assumption,
    CognitiveResult,
    ICognitiveOperation,
    TransparencyAnnotation,
    UncertaintyInterval,
)
from nucleus.Z_Microkernel.organs.meta_protocol.operations.op1_future_lookback import (
    FutureLookbackOperation,
)
from nucleus.Z_Microkernel.organs.meta_protocol.operations.op2_multi_perspective import (
    MultiPerspectiveOperation,
)

__all__ = [
    "ICognitiveOperation",
    "CognitiveResult",
    "TransparencyAnnotation",
    "Assumption",
    "UncertaintyInterval",
    "FutureLookbackOperation",
    "MultiPerspectiveOperation",
]

