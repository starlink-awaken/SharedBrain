# ---
# Type: Interface
# Status: ACTIVE
# Layer: L1
# Domain: nucleus.interfaces
# ---
"""Facade: Re-export from Z-Spore interfaces (TD-023 migration)."""
from nucleus.Z_Spore.interfaces.bos_uri import (  # noqa: F401
    _TRACE_CONTEXT,
    BOSUri,
    ParsedBOSURI,
    parse_bos_uri,
)
