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
# Scrape ≡ Module
# 内涵 ≝ {Scrape}
# 外延 ≝ {e | e ∈ Scripts ∧ implements(e, Scrape)}
# 功能 ⊢ {Init_Scrape, Execute_Scrape, Validate_Scrape}
# =============================================================================

# ---
# domain: scripts
# layer: tool
# status: compatibility
# ---
"""Compatibility facade for :mod:`workflows.perception.scrape`."""

from workflows.perception.scrape import scrape_url

__all__ = ["scrape_url"]
