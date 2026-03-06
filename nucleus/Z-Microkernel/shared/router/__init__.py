"""
---
Type: Redirect
Status: DEPRECATED
Layer: Compatibility
Summary: Backward compatibility redirect for relocated router module
---

DEPRECATED: This module has been relocated to nucleus.Z_Microkernel.mesh.routing

Migration Timeline:
- 2025-Q1: Redirects active, deprecation warnings issued
- 2025-Q2: Redirects will be removed

How to Update Your Code:
    # Old (deprecated)
    from nucleus.Z_Microkernel.shared.router import LRUCache

    # New (correct)
    from nucleus.Z_Microkernel.mesh.routing import LRUCache
"""

import warnings

warnings.warn(
    "nucleus.Z_Microkernel.shared.router has moved to nucleus.Z_Microkernel.mesh.routing. "
    "Update your imports by 2025-Q2.",
    DeprecationWarning,
    stacklevel=2
)

# Re-export everything from new location
from nucleus.Z_Microkernel.mesh.routing import *  # noqa: F401, F403
from nucleus.Z_Microkernel.mesh.routing import __all__  # noqa: F401
