"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: L1
Summary: Resource Isolation - Cross-platform resource control for CPU, memory, and I/O.
Tags:
  - resources
  - cgroups
  - resource-limits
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


import sys

from .interfaces import IResourceController, ResourceLimits, ResourceUsage

# Platform-specific imports
if sys.platform == "linux":
    from .cgroup_controller import CgroupResourceController

    _default_controller_class = CgroupResourceController
elif sys.platform == "darwin":
    from .darwin_fallback import DarwinResourceController

    _default_controller_class = DarwinResourceController
else:
    # Fallback for other platforms
    from .darwin_fallback import DarwinResourceController

    _default_controller_class = DarwinResourceController


def get_resource_controller() -> IResourceController:
    """Get the default resource controller for the current platform.

    Returns:
        Platform-specific resource controller instance
    """
    return _default_controller_class()


__all__ = [
    "IResourceController",
    "ResourceLimits",
    "ResourceUsage",
    "CgroupResourceController",
    "DarwinResourceController",
    "get_resource_controller",
]
