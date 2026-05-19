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

"""
D-Memory: Vector Storage Abstraction Layer

Provides a unified interface for vector storage backends, supporting both
high-performance LanceDB (optional) and zero-dependency NumPy+SQLite (default).

Backends:
- NumPyBackend: Zero-dependency, deterministic hash embeddings
- LanceDBBackend: Optional, semantic embeddings with IVF-PQ indexing
"""


from .base import VectorStoreBackend
from .lancedb_backend import LanceDBBackend
from .numpy_backend import NumPyBackend

__all__ = [
    "VectorStoreBackend",
    "NumPyBackend",
    "LanceDBBackend",
]
