# ---
# domain: scripts
# layer: tool
# status: compatibility
# ---
"""Compatibility facade for :mod:`workflows.scenario3.run_pipeline`."""
from __future__ import annotations

from workflows.scenario3.run_pipeline import (
    main,
    phase1_decompose,
    phase2_retrieve,
    phase3_insight,
    phase4_verify,
)

__all__ = ["main", "phase1_decompose", "phase2_retrieve", "phase3_insight", "phase4_verify"]


if __name__ == "__main__":
    main()
