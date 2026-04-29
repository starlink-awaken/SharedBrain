# ---
# domain: scripts
# layer: tool
# status: compatibility
# ---
"""Compatibility facade for :mod:`workflows.scenario2.detect_conflicts`."""
from __future__ import annotations

from workflows.scenario2.detect_conflicts import (
    generate_report,
    get_all_conflicts,
    get_conflict_via_definitions,
    main,
)

__all__ = ["generate_report", "get_all_conflicts", "get_conflict_via_definitions", "main"]


if __name__ == "__main__":
    main()
