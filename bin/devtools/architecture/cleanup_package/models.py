"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
Layer: L3
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Models ≡ Module
# 内涵 ≝ {Models}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, Models)}
# 功能 ⊢ {Init_Models, Execute_Models, Validate_Models}
# =============================================================================

# Type: Module
# Status: Active
# Version: 1.0.0
# Owner: '@Architect'
# Layer: Scripts
# Summary: 'Core data models for architecture cleanup system'
#
# Data models for architecture cleanup operations, validation, and reporting.

import logging
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path

_log = logging.getLogger(__name__)


class OperationType(Enum):
    """Type of directory operation."""

    MOVE = "move"
    MERGE = "merge"
    DELETE = "delete"


class Phase(Enum):
    """Cleanup phase priority."""

    P0 = "P0"  # Critical
    P1 = "P1"  # Important
    P2 = "P2"  # Nice-to-have


class RecoveryAction(Enum):
    """Action to take on error."""

    SKIP_OPERATION = "skip"
    ROLLBACK_TO_CHECKPOINT = "rollback"
    ABORT_CLEANUP = "abort"
    LOG_AND_CONTINUE = "continue"


@dataclass
class Operation:
    """Represents a single directory operation."""

    type: OperationType
    source: Path
    destination: Path | None
    description: str
    create_redirect: bool = True
    deprecation_message: str = ""

    def __post_init__(self) -> None:
        """Convert string paths to Path objects."""
        if isinstance(self.source, str):
            self.source = Path(self.source)
        if isinstance(self.destination, str):
            self.destination = Path(self.destination)


@dataclass
class Checkpoint:
    """Git checkpoint for rollback."""

    commit_hash: str
    phase: Phase
    operation: str
    timestamp: datetime
    message: str


@dataclass
class OperationResult:
    """Result of a directory operation."""

    success: bool
    operation: Operation
    checkpoint: Checkpoint
    files_affected: list[Path] = field(default_factory=list)
    imports_updated: int = 0
    error: str | None = None


@dataclass
class ValidationCheck:
    """Individual validation check result."""

    name: str
    passed: bool
    message: str


@dataclass
class ValidationResult:
    """Result of validation check."""

    passed: bool
    checks: list[ValidationCheck] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


@dataclass
class ComplianceReport:
    """Architecture compliance report."""

    compliance_percentage: float
    nucleus_structure_valid: bool
    microkernel_structure_valid: bool
    organs_structure_valid: bool
    deprecated_dirs_marked: bool
    violations: list[str] = field(default_factory=list)
    recommendations: list[str] = field(default_factory=list)


@dataclass
class TestFailure:
    """Individual test failure."""

    test_name: str
    error: str


@dataclass
class TestResult:
    """Result of test execution."""

    passed: bool
    total_tests: int
    passed_tests: int
    failed_tests: int
    skipped_tests: int
    duration: float
    failures: list[TestFailure] = field(default_factory=list)


@dataclass
class PhaseResult:
    """Result of a cleanup phase."""

    phase: Phase
    success: bool
    operations: list[OperationResult] = field(default_factory=list)
    test_result: TestResult | None = None
    compliance_report: ComplianceReport | None = None
    duration: float = 0.0


@dataclass
class CleanupResult:
    """Result of complete cleanup workflow."""

    success: bool
    phases: list[PhaseResult] = field(default_factory=list)
    final_compliance: ComplianceReport | None = None
    total_duration: float = 0.0


@dataclass
class CleanupConfig:
    """Configuration for cleanup operations organized by priority."""

    p0_operations: list[Operation] = field(default_factory=list)
    p1_operations: list[Operation] = field(default_factory=list)
    p2_operations: list[Operation] = field(default_factory=list)
    dry_run: bool = False
    create_backups: bool = True
    run_tests_after_each_op: bool = True

    def get_operations(self, phase: Phase) -> list[Operation]:
        """Get operations for a specific phase."""
        match phase:
            case Phase.P0:
                return self.p0_operations
            case Phase.P1:
                return self.p1_operations
            case Phase.P2:
                return self.p2_operations


@dataclass
class CleanupMetrics:
    """Metrics collected during cleanup."""

    # Operation metrics
    total_operations: int = 0
    successful_operations: int = 0
    failed_operations: int = 0
    rollbacks: int = 0

    # File metrics
    files_moved: int = 0
    files_merged: int = 0
    files_deleted: int = 0
    imports_updated: int = 0
    redirects_created: int = 0

    # Test metrics
    test_runs: int = 0
    total_tests_executed: int = 0
    test_failures: int = 0

    # Compliance metrics
    initial_compliance: float = 0.0
    final_compliance: float = 0.0
    compliance_improvement: float = 0.0

    # Performance metrics
    total_duration: float = 0.0
    average_operation_duration: float = 0.0
    test_suite_duration: float = 0.0
