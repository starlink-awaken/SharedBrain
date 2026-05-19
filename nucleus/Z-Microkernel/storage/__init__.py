"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: L1
Summary: Universal Storage DAL - Abstract storage interface for multiple backends.
Tags:
  - storage
  - dal
  - abstraction
Authority: conductor/tracks/next_phase_technical_plan_20260317/TECHNICAL_PLAN.md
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


from .file_blob_provider import FileBlobProvider
from .interfaces import IBlobProvider, IRelationalProvider, IStorageProvider
from .sqlite_provider import SQLiteRelationalProvider

__all__ = [
    "IStorageProvider",
    "IRelationalProvider",
    "IBlobProvider",
    "SQLiteRelationalProvider",
    "FileBlobProvider",
]
