# ---
# domain: scripts
# layer: tool
# status: compatibility
# ---
"""Compatibility facade for :mod:`workflows.scenario2.apply_weighted_merge`."""
from __future__ import annotations

from workflows.scenario2.apply_weighted_merge import (
    apply_weights,
    generate_report,
    load_and_weight,
    main,
)

__all__ = ["apply_weights", "generate_report", "load_and_weight", "main"]


if __name__ == "__main__":
    main()
