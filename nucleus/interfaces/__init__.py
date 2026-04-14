"""
---
Type: Infrastructure
Layer: L0
Domain: nucleus
Status: DEPRECATED
Version: 2.0.0
Summary: Backward compatibility shim - interfaces moved to nucleus.Z_Spore.interfaces
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-ST01-04_membrane_specification.md
---

⚠️ DEPRECATION WARNING ⚠️

This module is a backward compatibility shim. All interfaces have been moved to:
    nucleus.Z_Spore.interfaces

Please update your imports:
    OLD: from nucleus.interfaces import X
    NEW: from nucleus.Z_Spore.interfaces import X

This shim will be removed in a future version.
"""

import sys
import warnings
from types import ModuleType

# Emit deprecation warning on first import
warnings.warn(
    "nucleus.interfaces is deprecated. "
    "Use nucleus.Z_Spore.interfaces instead. "
    "See: .plan/phase4_architecture_fix_strategy.md",
    DeprecationWarning,
    stacklevel=2
)

# Import and re-export everything from Z_Spore.interfaces
try:
    from nucleus.Z_Spore.interfaces import *  # noqa: F403
    from nucleus.Z_Spore.interfaces import __all__ as _z_spore_all
    __all__ = _z_spore_all
except ImportError as e:
    # Fallback for during migration
    warnings.warn(f"Could not import from nucleus.Z_Spore.interfaces: {e}", ImportWarning, stacklevel=2)
    __all__ = []

# Create module-level proxy for lazy attribute access
class _CompatibilityModule(ModuleType):
    """Proxy module that forwards to Z_Spore.interfaces."""

    def __getattr__(self, name):
        try:
            from nucleus.Z_Spore import interfaces as _z_interfaces
            return getattr(_z_interfaces, name)
        except AttributeError as e:
            raise AttributeError(f"module 'nucleus.interfaces' has no attribute '{name}'") from e

# Replace this module with proxy
_compat_module = _CompatibilityModule(__name__)
_compat_module.__dict__.update(sys.modules[__name__].__dict__)
sys.modules[__name__] = _compat_module
