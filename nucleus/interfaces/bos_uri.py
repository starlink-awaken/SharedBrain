# ---
# Type: Interface
# Status: ACTIVE
# Layer: L1
# Domain: nucleus.interfaces
# ---
"""Facade: Re-export from Z-Spore interfaces (TD-023 migration)."""
from contextvars import ContextVar
from typing import Any

from nucleus.Z_Spore.interfaces import bos_uri as _spore_bos_uri

_TRACE_CONTEXT: ContextVar[dict[str, Any] | None] = _spore_bos_uri._TRACE_CONTEXT
BOSUri = _spore_bos_uri.BOSUri
ParsedBOSURI = _spore_bos_uri.ParsedBOSURI
parse_bos_uri = _spore_bos_uri.parse_bos_uri

__all__ = ["_TRACE_CONTEXT", "BOSUri", "ParsedBOSURI", "parse_bos_uri"]
