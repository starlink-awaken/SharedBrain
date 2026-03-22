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
# Orchestrator ≡ Orchestrator
# 内涵 ≝ {Orchestrator}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, Orchestrator)}
# 功能 ⊢ {Init_Orchestrator, Execute_Orchestrator, Validate_Orchestrator}
# =============================================================================

"""
---
Type: Module
Status: Active
Version: 1.0.0
Owner: '@Architect'
Layer: Scripts
Summary: 'Orchestrator for coordinating architecture cleanup workflow'
---

Orchestrator for managing phased cleanup operations with validation and rollback.
"""

import logging
from datetime import datetime
from pathlib import Path

from .backup_manager import BackupManager
from .directory_operations import DirectoryOperations
from .models import (
    Checkpoint,
    CleanupConfig,
    CleanupMetrics,
    CleanupResult,
    OperationResult,
    Phase,
    PhaseResult,
)
from .test_runner import TestRunner
from .validator_engine import ValidatorEngine

_log = logging.getLogger(__name__)

_ORCHESTRATOR_ROLLBACK_ERRORS = (
    OSError,
    RuntimeError,
    TypeError,
    ValueError,
)
_ORCHESTRATOR_SUPPORTED_ERROR_MODULE_PREFIXES = (
    "bin.devtools.architecture.cleanup_package.backup_manager",
    "builtins",
)


def _is_supported_cleanup_orchestrator_error(exc: BaseException) -> bool:
    module_name = type(exc).__module__
    return any(
        module_name == prefix or module_name.startswith(f"{prefix}.")
        for prefix in _ORCHESTRATOR_SUPPORTED_ERROR_MODULE_PREFIXES
    )


class CleanupOrchestrator:
    """Coordinates the entire architecture cleanup workflow."""

    def __init__(
        self,
        config: CleanupConfig,
        root_path: Path | None = None
    ):
        """
        Initialize orchestrator with configuration.

        Args:
            config: Cleanup configuration with P0/P1/P2 operations
            root_path: Root path of the repository (defaults to current directory)
        """
        self.config = config
        self.root_path = root_path or Path.cwd()

        # Initialize components
        self.backup_manager = BackupManager(self.root_path)
        self.directory_ops = DirectoryOperations(config.dry_run)
        self.validator = ValidatorEngine(self.root_path)
        self.test_runner = TestRunner(self.root_path)

        # Metrics tracking
        self.metrics = CleanupMetrics()

        _log.info(f"CleanupOrchestrator initialized (dry_run={config.dry_run})")

    def execute_cleanup(self) -> CleanupResult:
        """
        Execute complete cleanup workflow with P0 → P1 → P2 phases.

        Returns:
            CleanupResult with results from all phases
        """
        _log.info("Starting complete cleanup workflow")
        start_time = datetime.now()

        # Create initial checkpoint
        if self.config.create_backups and not self.config.dry_run:
            initial_checkpoint = self.backup_manager.create_checkpoint(
                Phase.P0,
                "Initial state before cleanup"
            )
            _log.info(f"Created initial checkpoint: {initial_checkpoint.commit_hash}")

        # Get initial compliance
        initial_compliance = self.validator.validate_architecture_compliance()
        self.metrics.initial_compliance = initial_compliance.compliance_percentage
        _log.info(f"Initial compliance: {initial_compliance.compliance_percentage:.1f}%")

        # Execute phases in order
        phases = [Phase.P0, Phase.P1, Phase.P2]
        phase_results = []

        for phase in phases:
            _log.info(f"Starting phase {phase.name}")
            phase_result = self.execute_phase(phase)
            phase_results.append(phase_result)

            if not phase_result.success:
                _log.error(f"Phase {phase.name} failed, aborting cleanup")
                break

            _log.info(f"Phase {phase.name} completed successfully")

        # Get final compliance
        final_compliance = self.validator.validate_architecture_compliance()
        self.metrics.final_compliance = final_compliance.compliance_percentage
        self.metrics.compliance_improvement = (
            final_compliance.compliance_percentage - initial_compliance.compliance_percentage
        )

        # Calculate total duration
        total_duration = (datetime.now() - start_time).total_seconds()
        self.metrics.total_duration = total_duration

        # Calculate average operation duration
        if self.metrics.total_operations > 0:
            self.metrics.average_operation_duration = (
                total_duration / self.metrics.total_operations
            )

        success = all(pr.success for pr in phase_results)

        _log.info(
            f"Cleanup workflow completed: success={success}, "
            f"compliance={final_compliance.compliance_percentage:.1f}%, "
            f"duration={total_duration:.1f}s"
        )

        return CleanupResult(
            success=success,
            phases=phase_results,
            final_compliance=final_compliance,
            total_duration=total_duration
        )

    def execute_phase(self, phase: Phase) -> PhaseResult:
        """
        Execute a single cleanup phase with validation and rollback.

        Args:
            phase: Phase to execute (P0, P1, or P2)

        Returns:
            PhaseResult with operation results and test results
        """
        _log.info(f"Executing phase {phase.name}")
        start_time = datetime.now()

        # Get operations for this phase
        operations = self.config.get_operations(phase)
        if not operations:
            _log.warning(f"No operations defined for phase {phase.name}")
            return PhaseResult(
                phase=phase,
                success=True,
                operations=[],
                duration=0.0
            )

        _log.info(f"Phase {phase.name} has {len(operations)} operations")

        # Validate pre-phase state
        pre_validation = self.validator.validate_architecture_compliance()
        _log.info(f"Pre-phase compliance: {pre_validation.compliance_percentage:.1f}%")

        # Execute operations sequentially
        operation_results = []
        for i, operation in enumerate(operations, 1):
            _log.info(
                f"Operation {i}/{len(operations)}: {operation.description}"
            )

            result = self._execute_operation(phase, operation)
            operation_results.append(result)

            if not result.success:
                _log.error(f"Operation failed: {result.error}")
                # Rollback already handled in _execute_operation
                break

        # Check if all operations succeeded
        all_success = all(r.success for r in operation_results)

        # Run test suite if configured and all operations succeeded
        test_result = None
        if all_success and self.config.run_tests_after_each_op and not self.config.dry_run:
            _log.info("Running test suite after phase completion")
            test_result = self.test_runner.run_full_suite()
            self.metrics.test_runs += 1
            self.metrics.total_tests_executed += test_result.total_tests
            self.metrics.test_failures += test_result.failed_tests
            self.metrics.test_suite_duration += test_result.duration

            if not test_result.passed:
                _log.error("Test suite failed after phase, rolling back phase")
                self.rollback_to_phase(phase)
                all_success = False

        # Generate compliance report
        post_validation = self.validator.validate_architecture_compliance()
        _log.info(f"Post-phase compliance: {post_validation.compliance_percentage:.1f}%")

        duration = (datetime.now() - start_time).total_seconds()

        return PhaseResult(
            phase=phase,
            success=all_success,
            operations=operation_results,
            test_result=test_result,
            compliance_report=post_validation,
            duration=duration
        )

    def _execute_operation(self, phase: Phase, operation) -> OperationResult:
        """
        Execute a single operation with checkpoint, validation, and rollback.

        Args:
            phase: Current phase
            operation: Operation to execute

        Returns:
            OperationResult with operation details and results
        """
        self.metrics.total_operations += 1

        # Step 1: Create checkpoint
        checkpoint = None
        if self.config.create_backups and not self.config.dry_run:
            checkpoint = self.backup_manager.create_checkpoint(
                phase,
                f"{operation.type.value}: {operation.description}"
            )
            _log.info(f"Created checkpoint: {checkpoint.commit_hash}")
        else:
            # Create dummy checkpoint for dry-run
            checkpoint = Checkpoint(
                commit_hash="dry-run",
                phase=phase,
                operation=operation.description,
                timestamp=datetime.now(),
                message=f"DRY-RUN: {operation.description}"
            )

        # Step 2: Pre-operation validation
        pre_validation = self.validator.validate_pre_operation(operation)
        if not pre_validation.passed:
            _log.error(f"Pre-operation validation failed: {pre_validation.errors}")
            self.metrics.failed_operations += 1
            return OperationResult(
                success=False,
                operation=operation,
                checkpoint=checkpoint,
                error=f"Pre-operation validation failed: {', '.join(pre_validation.errors)}"
            )

        # Step 3: Execute operation
        try:
            from .models import OperationType

            if operation.type == OperationType.MOVE:
                op_result = self.directory_ops.move_directory(
                    operation.source,
                    operation.destination,
                    update_imports=True
                )
            elif operation.type == OperationType.MERGE:
                op_result = self.directory_ops.merge_directories(
                    operation.source,
                    operation.destination
                )
            elif operation.type == OperationType.DELETE:
                op_result = self.directory_ops.delete_directory(
                    operation.source,
                    create_redirect=operation.create_redirect
                )
            else:
                raise ValueError(f"Unknown operation type: {operation.type}")

            if not op_result.success:
                _log.error(f"Operation execution failed: {op_result.error}")
                self.metrics.failed_operations += 1
                if not self.config.dry_run:
                    self._rollback_operation(checkpoint)
                return op_result

            # Update metrics
            self.metrics.successful_operations += 1
            self.metrics.files_moved += len(op_result.files_affected)
            self.metrics.imports_updated += op_result.imports_updated
            if operation.create_redirect:
                self.metrics.redirects_created += 1

        except (OSError, ValueError) as e:
            _log.error(f"Operation execution failed with exception: {e}", exc_info=True)
            self.metrics.failed_operations += 1
            if not self.config.dry_run:
                self._rollback_operation(checkpoint)
            return OperationResult(
                success=False,
                operation=operation,
                checkpoint=checkpoint,
                error=f"Operation execution failed: {str(e)}"
            )

        # Step 4: Post-operation validation
        if not self.config.dry_run:
            post_validation = self.validator.validate_post_operation(operation)
            if not post_validation.passed:
                _log.error(f"Post-operation validation failed: {post_validation.errors}")
                self._rollback_operation(checkpoint)
                self.metrics.failed_operations += 1
                self.metrics.successful_operations -= 1
                return OperationResult(
                    success=False,
                    operation=operation,
                    checkpoint=checkpoint,
                    error=f"Post-operation validation failed: {', '.join(post_validation.errors)}"
                )

        # Step 5: Run tests if configured
        if self.config.run_tests_after_each_op and not self.config.dry_run:
            _log.info("Running test suite after operation")
            test_result = self.test_runner.run_full_suite()
            self.metrics.test_runs += 1
            self.metrics.total_tests_executed += test_result.total_tests
            self.metrics.test_failures += test_result.failed_tests
            self.metrics.test_suite_duration += test_result.duration

            if not test_result.passed:
                _log.error("Test suite failed after operation, rolling back")
                self._rollback_operation(checkpoint)
                self.metrics.failed_operations += 1
                self.metrics.successful_operations -= 1
                return OperationResult(
                    success=False,
                    operation=operation,
                    checkpoint=checkpoint,
                    error=f"Test suite failed: {test_result.failed_tests} failures"
                )

        _log.info(f"Operation completed successfully: {operation.description}")
        return op_result

    def _rollback_operation(self, checkpoint: Checkpoint) -> None:
        """
        Rollback to checkpoint after operation failure.

        Args:
            checkpoint: Checkpoint to rollback to
        """
        _log.warning(f"Rolling back to checkpoint: {checkpoint.commit_hash}")
        try:
            self.backup_manager.rollback_to_checkpoint(checkpoint)
            self.metrics.rollbacks += 1
            _log.info("Rollback completed successfully")
        except _ORCHESTRATOR_ROLLBACK_ERRORS as e:
            if not _is_supported_cleanup_orchestrator_error(e):
                raise
            _log.error(f"Rollback failed: {e}", exc_info=True)
            raise RuntimeError(f"CRITICAL: Rollback failed: {e}") from e

    def rollback_to_phase(self, phase: Phase) -> None:
        """
        Rollback all changes to the beginning of specified phase.

        Args:
            phase: Phase to rollback to
        """
        _log.warning(f"Rolling back to beginning of phase {phase.name}")

        # Get checkpoint history
        checkpoints = self.backup_manager.get_checkpoint_history()

        # Find first checkpoint for this phase
        phase_checkpoint = None
        for checkpoint in reversed(checkpoints):
            if checkpoint.phase == phase:
                phase_checkpoint = checkpoint
                break

        if not phase_checkpoint:
            _log.error(f"No checkpoint found for phase {phase.name}")
            raise ValueError(f"No checkpoint found for phase {phase.name}")

        # Rollback to phase checkpoint
        self._rollback_operation(phase_checkpoint)
        _log.info(f"Rolled back to phase {phase.name}")

    def generate_report(self) -> str:
        """
        Generate cleanup summary report.

        Returns:
            Formatted report string
        """
        report = []
        report.append("=" * 80)
        report.append("ARCHITECTURE CLEANUP SUMMARY")
        report.append("=" * 80)
        report.append("")

        # Operation metrics
        report.append("Operation Metrics:")
        report.append(f"  Total operations: {self.metrics.total_operations}")
        report.append(f"  Successful: {self.metrics.successful_operations}")
        report.append(f"  Failed: {self.metrics.failed_operations}")
        report.append(f"  Rollbacks: {self.metrics.rollbacks}")
        report.append("")

        # File metrics
        report.append("File Metrics:")
        report.append(f"  Files moved: {self.metrics.files_moved}")
        report.append(f"  Files merged: {self.metrics.files_merged}")
        report.append(f"  Files deleted: {self.metrics.files_deleted}")
        report.append(f"  Imports updated: {self.metrics.imports_updated}")
        report.append(f"  Redirects created: {self.metrics.redirects_created}")
        report.append("")

        # Test metrics
        report.append("Test Metrics:")
        report.append(f"  Test runs: {self.metrics.test_runs}")
        report.append(f"  Total tests executed: {self.metrics.total_tests_executed}")
        report.append(f"  Test failures: {self.metrics.test_failures}")
        report.append(f"  Test suite duration: {self.metrics.test_suite_duration:.1f}s")
        report.append("")

        # Compliance metrics
        report.append("Compliance Metrics:")
        report.append(f"  Initial compliance: {self.metrics.initial_compliance:.1f}%")
        report.append(f"  Final compliance: {self.metrics.final_compliance:.1f}%")
        report.append(f"  Improvement: +{self.metrics.compliance_improvement:.1f}%")
        report.append("")

        # Performance metrics
        report.append("Performance Metrics:")
        report.append(f"  Total duration: {self.metrics.total_duration:.1f}s")
        report.append(f"  Average operation duration: {self.metrics.average_operation_duration:.1f}s")
        report.append("")

        report.append("=" * 80)

        return "\n".join(report)
