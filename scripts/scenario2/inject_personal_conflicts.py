# ---
# domain: scripts
# layer: tool
# status: compatibility
# ---
"""Compatibility facade for :mod:`workflows.scenario2.inject_personal_conflicts`."""
from __future__ import annotations

from workflows.scenario2.inject_personal_conflicts import inject_conflicts, main

__all__ = ["inject_conflicts", "main"]


if __name__ == "__main__":
    main()
