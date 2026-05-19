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
# Bos Uri Parser ≡ Parser
# 内涵 ≝ {Bos, Uri, Parser}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, BosUriParser)}
# 功能 ⊢ {Bos_Uri, Uri_Parser, Parser_Init}
# =============================================================================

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

