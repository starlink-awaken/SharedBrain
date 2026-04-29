# ---
# domain: scripts
# layer: tool
# status: compatibility
# ---
"""Compatibility facade for :mod:`workflows.scenario3.insight_generator`."""
from __future__ import annotations

from workflows.scenario3.insight_generator import (
    analyze_facts,
    generate_report,
    main,
    update_graph,
)

__all__ = ["analyze_facts", "generate_report", "main", "update_graph"]


if __name__ == "__main__":
    main()
