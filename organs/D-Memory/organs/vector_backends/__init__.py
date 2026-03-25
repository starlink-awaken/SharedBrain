"""
D-Memory: Vector Storage Abstraction Layer

Provides a unified interface for vector storage backends, supporting both
high-performance LanceDB (optional) and zero-dependency NumPy+SQLite (default).

Backends:
- NumPyBackend: Zero-dependency, deterministic hash embeddings
- LanceDBBackend: Optional, semantic embeddings with IVF-PQ indexing
"""

from __future__ import annotations

from .base import VectorStoreBackend
from .numpy_backend import NumPyBackend
from .lancedb_backend import LanceDBBackend

__all__ = [
    "VectorStoreBackend",
    "NumPyBackend",
    "LanceDBBackend",
]
