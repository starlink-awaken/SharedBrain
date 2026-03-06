"""
---
Type: Redirect
Status: DEPRECATED
Layer: Compatibility
Summary: Backward compatibility redirect for relocated shared module
---

DEPRECATED: This module has been relocated.

Migration Timeline:
- 2025-Q1: Redirects active, deprecation warnings issued
- 2025-Q2: Redirects will be removed

How to Update Your Code:
    # Old (deprecated)
    from nucleus.Z_Microkernel.shared.router import X

    # New (correct)
    from nucleus.Z_Microkernel.mesh.routing import X
"""

import warnings

def __getattr__(name: str):
    """Redirect imports to new location with deprecation warning."""
    if name == "router":
        warnings.warn(
            "nucleus.Z_Microkernel.shared.router has moved to nucleus.Z_Microkernel.mesh.routing. "
            "Update your imports by 2025-Q2.",
            DeprecationWarning,
            stacklevel=2
        )
        from nucleus.Z_Microkernel.mesh import routing
        return routing
    
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

__all__ = []
