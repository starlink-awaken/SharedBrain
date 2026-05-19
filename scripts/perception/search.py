from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Search ≡ Module
# 内涵 ≝ {Search}
# 外延 ≝ {e | e ∈ Scripts ∧ implements(e, Search)}
# 功能 ⊢ {Init_Search, Execute_Search, Validate_Search}
# =============================================================================

# ---
# domain: scripts
# layer: tool
# status: compatibility
# ---
"""Compatibility facade for :mod:`workflows.perception.search`."""

from workflows.perception.search import web_search

__all__ = ["web_search"]
