# ---
# Type: Interface
# Status: ACTIVE
# Layer: L1
# Domain: nucleus.interfaces
# ---
"""Facade: Re-export from Z-Spore interfaces (TD-023 migration)."""
from nucleus.Z_Spore.interfaces.rbac import (  # noqa: F401
    ROLE_ADMIN,
    ROLE_OPERATOR,
    ROLE_PLUGIN_DEV,
    ROLE_VIEWER,
    AccessDeniedError,
    Permission,
    Principal,
    RBACManager,
    Role,
    get_rbac_manager,
)

