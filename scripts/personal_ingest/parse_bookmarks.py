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
# Parse Bookmarks ≡ Module
# 内涵 ≝ {Parse, Bookmarks}
# 外延 ≝ {e | e ∈ Scripts ∧ implements(e, ParseBookmarks)}
# 功能 ⊢ {Parse_Bookmarks, Init_Parse, Validate_Bookmarks}
# =============================================================================

# ---
# domain: scripts
# layer: tool
# status: compatibility
# ---
"""Compatibility facade for :mod:`workflows.personal_ingest.parse_bookmarks`."""

from pathlib import Path

if __name__ == "__main__":
    import runpy

    runpy.run_path(
        str(Path(__file__).resolve().parents[2] / "workflows/personal_ingest/parse_bookmarks.py"),
        run_name="__main__",
    )
else:
    from workflows.personal_ingest.parse_bookmarks import parse_file, to_jsonld

    __all__ = ["parse_file", "to_jsonld"]
