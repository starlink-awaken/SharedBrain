"""
---
Type: Module
Status: ACTIVE
Version: 2.0.0
Owner: '@Architect'
Layer: Z-Microkernel
Summary: "Storage Infrastructure - 存储基础设施"
---

Storage Infrastructure Module

提供持久化、SQLite、Blob存储和跟踪记录。
"""

from nucleus.Z_Microkernel.infrastructure.storage.persistence_provider import PersistenceProvider
from nucleus.Z_Microkernel.infrastructure.storage.sqlite_provider import SQLiteRelationalPlugin
from nucleus.Z_Microkernel.infrastructure.storage.local_blob_provider import LocalFSBlobPlugin
from nucleus.Z_Microkernel.infrastructure.storage.trace_provider import TraceProvider
from nucleus.Z_Microkernel.infrastructure.storage.storage_exceptions import StorageException

# Backward compatibility aliases
SQLiteProvider = SQLiteRelationalPlugin
LocalBlobProvider = LocalFSBlobPlugin

__all__ = [
    "PersistenceProvider",
    "SQLiteRelationalPlugin",
    "SQLiteProvider",  # Backward compatibility
    "LocalFSBlobPlugin",
    "LocalBlobProvider",  # Backward compatibility
    "TraceProvider",
    "StorageException",
]
