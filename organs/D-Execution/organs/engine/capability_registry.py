"""
---
Type: Organ
Status: ACTIVE
Owner: "@Prime"
---
"""

from __future__ import annotations

import sys

from nucleus.Z_Microkernel.organs import capability_registry as _canonical_capability_registry

sys.modules[__name__] = _canonical_capability_registry
