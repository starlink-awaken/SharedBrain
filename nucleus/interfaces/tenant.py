# ---
# Type: Interface
# Status: ACTIVE
# Layer: L1
# Domain: nucleus.interfaces
# ---
"""Facade: Re-export from Z-Spore interfaces (TD-023 migration)."""
from nucleus.Z_Spore.interfaces.tenant import (  # noqa: F401
    QuotaExceededError,
    Tenant,
    TenantManager,
    get_tenant_manager,
)

