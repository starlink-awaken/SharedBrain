"""
---
Type: Redirect
Status: DEPRECATED
Layer: Compatibility
Summary: Backward compatibility redirect for relocated logging module
---

DEPRECATED: This module has been relocated.

Migration Timeline:
- 2025-Q1: Redirects active, deprecation warnings issued
- 2025-Q2: Redirects will be removed

How to Update Your Code:
    # Old (deprecated)
    from nucleus.Z_Microkernel.logging import X

    # New (correct)
    from nucleus.Z_Microkernel.infrastructure.monitoring import X
"""

import warnings

def __getattr__(name: str):
    """Redirect imports to new location with deprecation warning."""
    warnings.warn(
        "nucleus.Z_Microkernel.logging has moved to nucleus.Z_Microkernel.infrastructure.monitoring. "
        "Update your imports by 2025-Q2.",
        DeprecationWarning,
        stacklevel=2
    )
    
    from nucleus.Z_Microkernel.infrastructure import monitoring
    return getattr(monitoring, name)

__all__ = []
