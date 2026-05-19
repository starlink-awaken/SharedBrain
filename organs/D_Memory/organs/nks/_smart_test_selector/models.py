from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Models ≡ Module
# 内涵 ≝ {Models}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Models)}
# 功能 ⊢ {Init_Models, Execute_Models, Validate_Models}
# =============================================================================

# ---
# domain: D-Memory
# layer: organ
# status: active
# ---

from dataclasses import dataclass


@dataclass
class SelectionTestInfo:
    """Information about a discovered test."""

    test_file: str
    test_function: str | None
    test_class: str | None
    line_number: int
    decorators: list[str]
    estimated_duration: float
    last_modified: float
    entity_mappings: list[str]


@dataclass
class SelectionItem:
    """A selected test with selection metadata."""

    test_file: str
    test_function: str | None
    selection_reason: str
    priority: int
    estimated_duration: float
    coverage_score: float
    strategy: str


@dataclass
class SelectionReport:
    """Complete test selection report."""

    selected_tests: list[SelectionItem]
    total_tests_in_suite: int
    selection_ratio: float
    estimated_duration: float
    coverage_percentage: float
    selection_breakdown: dict[str, int]
    parallel_groups: list[list[SelectionItem]]

    def to_dict(self) -> dict:
        """Convert report to dictionary format."""
        return {
            "selected_tests": [
                {
                    "test_file": t.test_file,
                    "test_function": t.test_function,
                    "selection_reason": t.selection_reason,
                    "priority": t.priority,
                    "estimated_duration": t.estimated_duration,
                    "coverage_score": t.coverage_score,
                    "strategy": t.strategy,
                }
                for t in self.selected_tests
            ],
            "total_tests_in_suite": self.total_tests_in_suite,
            "selection_ratio": round(self.selection_ratio, 4),
            "estimated_duration": round(self.estimated_duration, 2),
            "coverage_percentage": round(self.coverage_percentage, 4),
            "selection_breakdown": self.selection_breakdown,
            "parallel_group_count": len(self.parallel_groups),
        }

    def get_summary(self) -> str:
        """Generate human-readable summary."""
        lines = [
            "=" * 60,
            "SMART TEST SELECTION REPORT",
            "=" * 60,
            f"Selected: {len(self.selected_tests)} of {self.total_tests_in_suite} tests",
            f"Selection Ratio: {self.selection_ratio:.1%}",
            f"Estimated Duration: {self.estimated_duration:.1f}s",
            f"Coverage: {self.coverage_percentage:.1%}",
            f"Parallel Groups: {len(self.parallel_groups)}",
            "",
            "Selection Breakdown:",
        ]
        for strategy, count in self.selection_breakdown.items():
            lines.append(f"  {strategy}: {count}")
        lines.append("=" * 60)
        return "\n".join(lines)


@dataclass
class SelectionHistoryRecord:
    """Test execution history record."""

    test_file: str
    test_function: str | None
    passed: bool
    duration: float
    timestamp: float
    changed_files: list[str]
    failure_reason: str | None = None
