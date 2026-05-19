"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Microkernel/AGENTS.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Bos Uri ≡ Module
# 内涵 ≝ {Bos, Uri}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, BosUri)}
# 功能 ⊢ {Bos_Uri, Init_Bos, Validate_Uri}
# =============================================================================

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
