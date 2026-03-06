"""
---
Type: Redirect
Status: DEPRECATED
Layer: Compatibility
Summary: Backward compatibility redirect for relocated harness_config
---

DEPRECATED: This module has been relocated to nucleus.Z_Microkernel.infrastructure.config.harness_config

Migration Timeline:
- 2025-Q1: Redirects active, deprecation warnings issued
- 2025-Q2: Redirects will be removed

How to Update Your Code:
    # Old (deprecated)
    from nucleus.Z_Microkernel.config.harness_config import HarnessConfig

    # New (correct)
    from nucleus.Z_Microkernel.infrastructure.config.harness_config import HarnessConfig
"""

import warnings

warnings.warn(
    "nucleus.Z_Microkernel.config.harness_config has moved to nucleus.Z_Microkernel.infrastructure.config.harness_config. "
    "Update your imports by 2025-Q2.",
    DeprecationWarning,
    stacklevel=2
)

# Re-export everything from new location
from nucleus.Z_Microkernel.infrastructure.config.harness_config import *  # noqa: F401, F403
