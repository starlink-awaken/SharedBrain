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
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================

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

from nucleus.Z_Microkernel.infrastructure.storage.local_blob_provider import LocalFSBlobPlugin
from nucleus.Z_Microkernel.infrastructure.storage.persistence_provider import PersistenceProvider
from nucleus.Z_Microkernel.infrastructure.storage.sqlite_provider import SQLiteRelationalPlugin
from nucleus.Z_Microkernel.infrastructure.storage.storage_exceptions import StorageException
from nucleus.Z_Microkernel.infrastructure.storage.trace_provider import TraceProvider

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
