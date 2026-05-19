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
Storage layer for D-Harvest

Supports:
- EmbeddingCache: Cached embeddings for vector storage
- MarkdownFileStorageAdapter: Markdown file storage adapter
"""
from .cache import CachedEmbedding, EmbeddingCache
from .markdown_file_adapter import (
    MarkdownFileStorageAdapter,
    get_markdown_storage_adapter,
)

__all__ = [
    "EmbeddingCache",
    "CachedEmbedding",
    "MarkdownFileStorageAdapter",
    "get_markdown_storage_adapter",
]
