# ---
# domain: D-Logos
# layer: organ
# status: active
# version: 10.5.0
# owner: '@Architect'
# authority: organs/D-Logos/AGENTS.md
# ---
"""Compatibility facade for the AlignmentEngine public interface."""

from __future__ import annotations

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane as BaseMembrane
except (ModuleNotFoundError, ImportError):

    class BaseMembrane:  # type: ignore[no-redef]
        """Minimal stub used when the nucleus is not present."""


from ._alignment_engine import (
    AlignmentCategory,
    AlignmentEngine,
    AlignmentIssue,
    AlignmentSeverity,
    DocFreshnessScanner,
    EnhancedDiffReport,
    IndexAuditor,
    ScanResult,
)

__all__ = [
    "AlignmentEngine",
    "AlignmentCategory",
    "AlignmentIssue",
    "AlignmentSeverity",
    "EnhancedDiffReport",
    "ScanResult",
    "IndexAuditor",
    "DocFreshnessScanner",
]
