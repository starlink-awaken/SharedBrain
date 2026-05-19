from __future__ import annotations

"""
---
Type: Organ
Status: Active
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Summary: 'D-Logos Pipeline step implementations - scan, align, validate, evolve'
Authority: organs/D-Logos/AGENTS.md
Tags:
- pipeline
- steps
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



from .base import PipelineStep
from .core_steps import AlignStep, BatchAlignStep, BatchScanStep, ScanStep
from .governance_steps import AgentContextStep, RootNamespaceStep, SectionIndexStep
from .validation_steps import (
    BatchEvolveStep,
    BatchValidateStep,
    EvolveStep,
    ValidateStep,
)

__all__ = [
    "AgentContextStep",
    "AlignStep",
    "BatchAlignStep",
    "BatchEvolveStep",
    "BatchScanStep",
    "BatchValidateStep",
    "EvolveStep",
    "PipelineStep",
    "RootNamespaceStep",
    "ScanStep",
    "SectionIndexStep",
    "ValidateStep",
]
