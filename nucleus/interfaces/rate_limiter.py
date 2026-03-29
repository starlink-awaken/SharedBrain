# ---
# Type: Interface
# Status: ACTIVE
# Layer: L1
# Domain: nucleus.interfaces
# ---
"""Facade: Re-export from Z-Spore interfaces (TD-023 migration)."""
from nucleus.Z_Spore.interfaces.rate_limiter import (  # noqa: F401
    IRateLimiter,
    register_rate_limiter,
    get_registered_rate_limiter,
)

