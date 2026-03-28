"""Facade: Re-export from Z-Spore interfaces (TD-023 migration)."""
from nucleus.Z_Spore.interfaces.possession import (  # noqa: F401
    IPossessionManager,
    PossessionSession,
    PossessionState,
)
