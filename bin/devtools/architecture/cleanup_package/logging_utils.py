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
# Logging Utils ≡ Module
# 内涵 ≝ {Logging, Utils}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, LoggingUtils)}
# 功能 ⊢ {Logging_Utils, Init_Logging, Validate_Utils}
# =============================================================================

# Type: Module
# Status: Active
# Version: 1.0.0
# Owner: '@Architect'
# Layer: Scripts
# Summary: 'Logging infrastructure for cleanup operations'
#
# Structured logging for architecture cleanup with audit trail support.

import logging
from datetime import datetime
from pathlib import Path
from typing import TextIO

_log = logging.getLogger(__name__)


class CleanupLogger:
    """Structured logging for cleanup operations."""

    def __init__(self, log_file: Path | None = None, verbose: bool = False) -> None:
        """Initialize cleanup logger.

        Args:
            log_file: Optional path to log file for audit trail
            verbose: Enable verbose logging to console
        """
        self.log_file = log_file
        self.verbose = verbose
        self.audit_file: TextIO | None = None

        # Configure root logger
        level = logging.DEBUG if verbose else logging.INFO
        logging.basicConfig(
            level=level,
            format="[%(asctime)s] [%(levelname)s] %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )

        # Open audit file if provided
        if log_file:
            log_file.parent.mkdir(parents=True, exist_ok=True)
            self.audit_file = open(log_file, "a")
            self._audit("LOGGER_INIT", f"Cleanup logger initialized: {log_file}")

    def _audit(self, event_type: str, message: str) -> None:
        """Write to audit trail."""
        if self.audit_file:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            self.audit_file.write(f"{timestamp} | {event_type} | {message}\n")
            self.audit_file.flush()

    def log_phase_start(self, phase: str) -> None:
        """Log start of cleanup phase."""
        _log.info(f"Phase {phase} started")
        self._audit("PHASE_START", phase)

    def log_phase_complete(self, phase: str) -> None:
        """Log completion of cleanup phase."""
        _log.info(f"Phase {phase} completed successfully")
        self._audit("PHASE_COMPLETE", phase)

    def log_operation_start(self, operation_id: str, description: str) -> None:
        """Log start of individual operation."""
        _log.info(f"Operation: {description}")
        self._audit("OPERATION_START", f"{operation_id} | {description}")

    def log_checkpoint_created(self, commit_hash: str, operation_id: str) -> None:
        """Log checkpoint creation."""
        _log.debug(f"Checkpoint created: {commit_hash[:8]}")
        self._audit("CHECKPOINT", f"{commit_hash} | Before {operation_id}")

    def log_operation_success(
        self, operation_id: str, files_affected: int, imports_updated: int
    ) -> None:
        """Log successful operation with details."""
        _log.info(f"Operation completed: {files_affected} files, {imports_updated} imports updated")
        self._audit(
            "OPERATION_SUCCESS",
            f"{operation_id} | {files_affected} files, {imports_updated} imports",
        )

    def log_operation_failure(self, operation_id: str, error: str) -> None:
        """Log operation failure with error details."""
        _log.error(f"Operation failed: {error}")
        self._audit("OPERATION_FAILURE", f"{operation_id} | {error}")

    def log_rollback(self, commit_hash: str, reason: str) -> None:
        """Log rollback event."""
        _log.warning(f"Rolling back to {commit_hash[:8]}: {reason}")
        self._audit("ROLLBACK", f"{commit_hash} | {reason}")

    def log_test_start(self) -> None:
        """Log test suite execution start."""
        _log.info("Running test suite...")
        self._audit("TEST_START", "Full suite")

    def log_test_results(self, passed: int, failed: int, total: int) -> None:
        """Log test execution results."""
        if failed == 0:
            _log.info(f"Tests passed: {passed}/{total}")
            self._audit("TEST_SUCCESS", f"{passed}/{total} passed")
        else:
            _log.error(f"Tests failed: {failed}/{total}")
            self._audit("TEST_FAILURE", f"{failed}/{total} failed")

    def log_validation_start(self, validation_type: str) -> None:
        """Log validation start."""
        _log.debug(f"Validating: {validation_type}")
        self._audit("VALIDATION_START", validation_type)

    def log_validation_result(
        self, validation_type: str, passed: bool, errors: list[str]
    ) -> None:
        """Log validation result."""
        if passed:
            _log.debug(f"Validation passed: {validation_type}")
            self._audit("VALIDATION_SUCCESS", validation_type)
        else:
            _log.error(f"Validation failed: {validation_type}")
            for error in errors:
                _log.error(f"  - {error}")
            self._audit("VALIDATION_FAILURE", f"{validation_type} | {len(errors)} errors")

    def log_compliance_report(self, percentage: float, violations: int) -> None:
        """Log compliance report."""
        _log.info(f"Architecture Compliance: {percentage:.1f}% ({violations} violations)")
        self._audit("COMPLIANCE_REPORT", f"{percentage:.1f}% | {violations} violations")

    def close(self) -> None:
        """Close audit file."""
        if self.audit_file:
            self._audit("LOGGER_CLOSE", "Cleanup logger closed")
            self.audit_file.close()
            self.audit_file = None


def setup_cleanup_logging(
    log_file: Path | str | None = None, verbose: bool = False
) -> CleanupLogger:
    """Set up cleanup logging infrastructure.

    Args:
        log_file: Optional path to audit log file
        verbose: Enable verbose console logging

    Returns:
        Configured CleanupLogger instance
    """
    if log_file:
        log_file = Path(log_file)

    return CleanupLogger(log_file=log_file, verbose=verbose)
