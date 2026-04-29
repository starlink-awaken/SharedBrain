# ---
# domain: scripts
# layer: tool
# status: compatibility
# ---
"""Compatibility facade for :mod:`workflows.scenario3.task_decomposer`."""
from __future__ import annotations

from workflows.scenario3.task_decomposer import (
    DecomposedTask,
    DecompositionResult,
    DependencyGraph,
    TimelineEstimator,
    decompose,
    enhance_decomposition,
    format_decomposition,
    main,
)

__all__ = [
    "DecomposedTask",
    "DecompositionResult",
    "DependencyGraph",
    "TimelineEstimator",
    "decompose",
    "enhance_decomposition",
    "format_decomposition",
    "main",
]


if __name__ == "__main__":
    main()
