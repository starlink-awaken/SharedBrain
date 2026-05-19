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
# Ingest To Factgraph ≡ Module
# 内涵 ≝ {Ingest, To, Factgraph}
# 外延 ≝ {e | e ∈ Scripts ∧ implements(e, IngestToFactgraph)}
# 功能 ⊢ {Ingest_To, To_Factgraph, Factgraph_Init}
# =============================================================================

# ---
# domain: scripts
# layer: tool
# status: compatibility
# ---
"""Compatibility facade for :mod:`workflows.personal_ingest.ingest_to_factgraph`."""

from pathlib import Path

if __name__ == "__main__":
    import runpy

    runpy.run_path(
        str(Path(__file__).resolve().parents[2] / "workflows/personal_ingest/ingest_to_factgraph.py"),
        run_name="__main__",
    )
else:
    from workflows.personal_ingest.ingest_to_factgraph import inject_jsonld

    __all__ = ["inject_jsonld"]
