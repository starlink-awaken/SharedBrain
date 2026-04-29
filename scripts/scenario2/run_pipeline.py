# ---
# domain: scripts
# layer: tool
# status: compatibility
# ---
"""Compatibility facade for :mod:`workflows.scenario2.run_pipeline`."""
from __future__ import annotations

from workflows.scenario2.run_pipeline import (
    main,
    phase1_inject,
    phase2_detect,
    phase3_deliberate,
    phase4_merge,
    phase5_verify,
)

__all__ = [
    "main",
    "phase1_inject",
    "phase2_detect",
    "phase3_deliberate",
    "phase4_merge",
    "phase5_verify",
]


if __name__ == "__main__":
    main()
