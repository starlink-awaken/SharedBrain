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
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================

# ---
# domain: D-Logos
# layer: organ
# status: active
# version: 10.5.0
# owner: '@Architect'
# authority: organs/D-Logos/AGENTS.md
# ---
"""Internal AlignmentEngine implementation package."""

from .engine import AlignmentEngine
from .governance import DocFreshnessScanner, IndexAuditor
from .models import (
    AlignmentCategory,
    AlignmentIssue,
    AlignmentSeverity,
    EnhancedDiffReport,
    ScanResult,
)

__all__ = [
    "AlignmentEngine",
    "AlignmentCategory",
    "AlignmentIssue",
    "AlignmentSeverity",
    "EnhancedDiffReport",
    "ScanResult",
    "IndexAuditor",
    "DocFreshnessScanner",
]
