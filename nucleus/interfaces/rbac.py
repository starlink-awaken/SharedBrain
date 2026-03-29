# ---
# Type: Interface
# Status: ACTIVE
# Layer: L1
# Domain: nucleus.interfaces
# ---
"""Facade: Re-export from Z-Spore interfaces (TD-023 migration)."""
from nucleus.Z_Spore.interfaces.rbac import (  # noqa: F401
    Permission,
    Role,
    AccessDeniedError,
    Principal,
    RBACManager,
    get_rbac_manager,
    ROLE_ADMIN,
    ROLE_OPERATOR,
    ROLE_VIEWER,
    ROLE_PLUGIN_DEV,
)

