# ---
# Type: Interface
# Status: ACTIVE
# Layer: L1
# Domain: nucleus.interfaces
# ---
"""Facade: Re-export from Z-Spore interfaces (TD-023 migration)."""
from nucleus.Z_Spore.interfaces.surface_contract import (  # noqa: F401
    SurfaceContract,
    SurfaceContractError,
    SurfaceIngressKind,
    SurfaceRole,
)

