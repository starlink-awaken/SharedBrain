# ---
# Type: Interface
# Status: ACTIVE
# Layer: L1
# Domain: nucleus.interfaces
# ---
"""Facade: Re-export from Z-Spore interfaces.

This module exists for backward compatibility during the nucleus.interfaces
→ nucleus.Z_Spore.interfaces migration (TD-023).
New code should import from nucleus.Z_Spore.interfaces.role directly.
"""

from __future__ import annotations

from nucleus.Z_Spore.interfaces.role import (  # noqa: F401
    ActionType,
    IRole,
    Role,
    SoulSchema,
    Permission,
)
