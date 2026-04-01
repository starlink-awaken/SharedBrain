# ---
# Type: Interface
# Status: ACTIVE
# Layer: L1
# Domain: nucleus.interfaces
# ---
"""Facade: Re-export from Z-Spore interfaces (TD-023 migration)."""
from nucleus.Z_Spore.interfaces.bos_uri_parser import (  # noqa: F401
    BOSPatternMatchError,
    match_bos_pattern,
    parse_bos_pattern,
)

