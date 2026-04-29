# ---
# domain: scripts
# layer: tool
# status: compatibility
# ---
"""Compatibility facade for :mod:`workflows.scenario2.recall_verification`."""
from __future__ import annotations

from workflows.scenario2.recall_verification import (
    generate_report,
    main,
    query_knowledge,
    query_timeline,
    run_verification,
)

__all__ = ["generate_report", "main", "query_knowledge", "query_timeline", "run_verification"]


if __name__ == "__main__":
    main()
