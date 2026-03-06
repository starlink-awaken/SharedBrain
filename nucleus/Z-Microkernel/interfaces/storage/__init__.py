"""
---
Type: Redirect
Status: DEPRECATED
Layer: Compatibility
Summary: Backward compatibility redirect for relocated storage interfaces
---

DEPRECATED: This module has been relocated to nucleus.interfaces.microkernel.storage

Migration Timeline:
- 2025-Q1: Redirects active, deprecation warnings issued
- 2025-Q2: Redirects will be removed

How to Update Your Code:
    # Old (deprecated)
    from nucleus.Z_Microkernel.interfaces.storage import IStorageProvider

    # New (correct)
    from nucleus.interfaces.microkernel.storage import IStorageProvider
"""

import warnings

warnings.warn(
    "nucleus.Z_Microkernel.interfaces.storage has moved to nucleus.interfaces.microkernel.storage. "
    "Update your imports by 2025-Q2.",
    DeprecationWarning,
    stacklevel=2
)

# Re-export everything from canonical location
from nucleus.interfaces import storage as provider  # noqa: F401
from nucleus.interfaces.storage import IBlobProvider, IRelationalProvider  # noqa: F401

# IStorageProvider and IKVProvider are aliases kept for backward-compat callers
IStorageProvider = IBlobProvider
IKVProvider = IRelationalProvider

__all__ = ["IStorageProvider", "IRelationalProvider", "IKVProvider", "IBlobProvider", "provider"]
