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
    from nucleus.Z_Microkernel.interfaces.storage import provider

    # New (correct)
    from nucleus.interfaces.microkernel.storage import provider
"""

import warnings

warnings.warn(
    "nucleus.Z_Microkernel.interfaces.storage has moved to nucleus.interfaces.microkernel.storage. "
    "Update your imports by 2025-Q2.",
    DeprecationWarning,
    stacklevel=2
)

# Re-export everything from new location
from nucleus.interfaces.microkernel.storage import *  # noqa: F401, F403
