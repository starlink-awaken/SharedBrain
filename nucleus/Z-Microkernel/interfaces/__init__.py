"""
---
Type: Redirect
Status: DEPRECATED
Layer: Compatibility
Summary: Backward compatibility redirect for relocated interfaces module
---

DEPRECATED: This module has been relocated.

Migration Timeline:
- 2025-Q1: Redirects active, deprecation warnings issued
- 2025-Q2: Redirects will be removed

How to Update Your Code:
    # Old (deprecated)
    from nucleus.Z_Microkernel.interfaces import X

    # New (correct)
    from nucleus.interfaces.microkernel import X
"""

import warnings

def __getattr__(name: str):
    """Redirect imports to new location with deprecation warning."""
    warnings.warn(
        "nucleus.Z_Microkernel.interfaces has moved to nucleus.interfaces.microkernel. "
        "Update your imports by 2025-Q2.",
        DeprecationWarning,
        stacklevel=2
    )
    
    from nucleus.interfaces import microkernel
    return getattr(microkernel, name)

__all__ = []
