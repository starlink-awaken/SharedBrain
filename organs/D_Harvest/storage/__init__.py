# ---
# domain: D-Harvest
# layer: organ
# status: active
# ---
from __future__ import annotations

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
