# ---
# domain: scripts
# layer: tool
# status: compatibility
# ---
"""Compatibility facade for :mod:`workflows.reflection.bridge`."""
from __future__ import annotations

from workflows.reflection.bridge import (
    detect_patterns,
    extract_lessons,
    record_retrospective,
    run_reflect,
)

__all__ = ["detect_patterns", "extract_lessons", "record_retrospective", "run_reflect"]
