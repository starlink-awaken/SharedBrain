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
# Parse Notes ≡ Module
# 内涵 ≝ {Parse, Notes}
# 外延 ≝ {e | e ∈ Scripts ∧ implements(e, ParseNotes)}
# 功能 ⊢ {Parse_Notes, Init_Parse, Validate_Notes}
# =============================================================================

# ---
# domain: scripts
# layer: tool
# status: compatibility
# ---
"""Compatibility facade for :mod:`workflows.personal_ingest.parse_notes`."""

from pathlib import Path

if __name__ == "__main__":
    import runpy

    runpy.run_path(
        str(Path(__file__).resolve().parents[2] / "workflows/personal_ingest/parse_notes.py"),
        run_name="__main__",
    )
else:
    from workflows.personal_ingest.parse_notes import parse_file, parse_markdown, to_jsonld

    __all__ = ["parse_file", "parse_markdown", "to_jsonld"]
