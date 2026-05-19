from __future__ import annotations

#!/usr/bin/env python3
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
# Run Pipeline ≡ Pipeline
# 内涵 ≝ {Run, Pipeline}
# 外延 ≝ {e | e ∈ Scripts ∧ implements(e, RunPipeline)}
# 功能 ⊢ {Run_Pipeline, Init_Run, Validate_Pipeline}
# =============================================================================

# ---
# domain: scripts
# layer: tool
# status: compatibility
# ---
"""Compatibility facade for :mod:`workflows.personal_ingest.run_pipeline`."""

from pathlib import Path

if __name__ == "__main__":
    import runpy

    runpy.run_path(
        str(Path(__file__).resolve().parents[2] / "workflows/personal_ingest/run_pipeline.py"),
        run_name="__main__",
    )
else:
    from workflows.personal_ingest.run_pipeline import (
        main,
        phase1_extract,
        phase2_ingest,
        phase3_verify,
    )

    __all__ = ["main", "phase1_extract", "phase2_ingest", "phase3_verify"]
