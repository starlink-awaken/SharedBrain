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
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================

# ---
# domain: D-Harvest
# layer: organ
# status: active
# ---

"""
---
Type: Organ
Status: ACTIVE
Version: 2.0.0
Owner: '@Builder'
Authority: docs/25-implementation/knowledge-harvest-architecture-2026.md
Layer: L3
Summary: '知识收割系统 v2.0 - 统一的外部数据获取与记忆整合层'
"""

IContentExtractor = None
auto_patch_cognitive_loop = None
HarvestOrchestrator = None
QualityGate = None
SourceRegistry = None

try:
    from .extractors.base import IContentExtractor
except ImportError:
    pass

try:
    from .integration.auto_patch import auto_patch_cognitive_loop
except ImportError:
    pass

try:
    from .orchestrator import HarvestOrchestrator
except ImportError:
    pass

try:
    from .quality.gate import QualityGate
except ImportError:
    pass

try:
    from .sources.registry import SourceRegistry
except ImportError:
    pass

__all__ = [
    name
    for name, value in (
        ("HarvestOrchestrator", HarvestOrchestrator),
        ("SourceRegistry", SourceRegistry),
        ("IContentExtractor", IContentExtractor),
        ("QualityGate", QualityGate),
        ("auto_patch_cognitive_loop", auto_patch_cognitive_loop),
    )
    if value is not None
]
