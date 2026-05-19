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
# Vector Indexer ≡ Module
# 内涵 ≝ {Vector, Indexer}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, VectorIndexer)}
# 功能 ⊢ {Vector_Indexer, Init_Vector, Validate_Indexer}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: kernel
# status: active
# ---
# Re-export stub: canonical import path for VectorIndexer

from nucleus.Z_Spore.engine.vector_indexer import VectorIndexer

__all__ = ["VectorIndexer"]
