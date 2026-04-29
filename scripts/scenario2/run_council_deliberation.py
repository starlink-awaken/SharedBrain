# ---
# domain: scripts
# layer: tool
# status: compatibility
# ---
"""Compatibility facade for :mod:`workflows.scenario2.run_council_deliberation`."""
from __future__ import annotations

import asyncio

from workflows.scenario2.run_council_deliberation import (
    deliberate_conflicts,
    generate_report,
    main,
    run_deterministic_council,
    run_llm_council,
)

__all__ = [
    "deliberate_conflicts",
    "generate_report",
    "main",
    "run_deterministic_council",
    "run_llm_council",
]


if __name__ == "__main__":
    asyncio.run(main())
