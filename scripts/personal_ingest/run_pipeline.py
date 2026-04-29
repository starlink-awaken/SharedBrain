#!/usr/bin/env python3
# ---
# domain: scripts
# layer: tool
# status: compatibility
# ---
"""Compatibility facade for :mod:`workflows.personal_ingest.run_pipeline`."""
from __future__ import annotations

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
