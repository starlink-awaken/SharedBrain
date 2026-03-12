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
# Validator Engine ≡ Engine
# 内涵 ≝ {Validator, Engine}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, ValidatorEngine)}
# 功能 ⊢ {Validator_Engine, Init_Validator, Validate_Engine}
# =============================================================================

"""
---
Type: Module
Status: Active
Version: 1.0.0
Owner: '@Architect'
Layer: Scripts
Summary: 'Architecture compliance validation engine'
---

Validates directory structure against Microkernel Fractal Axioms (R0-ACT-SYS-AX01-05).
"""

import logging
import re
from pathlib import Path

from .models import ComplianceReport, Operation, ValidationCheck, ValidationResult

_log = logging.getLogger(__name__)


class ValidatorEngine:
    """Validates directory structure against architecture axioms."""

    # R0-ACT-SYS-AX01: Nucleus Layer Structure
    NUCLEUS_ALLOWED_DIRS = {
        "interfaces",
        "Z-Core",
        "Z-Microkernel",
        "Z-Spore",
        "__pycache__",  # Build artifact
    }

    # R0-ACT-SYS-AX02: Microkernel Core Directories
    MICROKERNEL_CORE_DIRS = {
        "gateways",
        "infrastructure",
        "mesh",
        "orchestrator",
        "organs",
        "syscall",
        "utilities",
    }

    # R0-ACT-SYS-AX03: Domain Organ Naming
    DOMAIN_ORGAN_PATTERN = r"^D-[A-Z][a-z]+$"

    # R0-ACT-SYS-AX04: Frozen Contracts
    FROZEN_PATHS = {
        "nucleus/interfaces/",
    }

    def __init__(self, root_path: Path | str = "."):
        """Initialize validator engine.

        Args:
            root_path: Path to repository root
        """
        self.root_path = Path(root_path)
        _log.debug(f"ValidatorEngine initialized for {self.root_path}")

    def validate_pre_operation(self, operation: Operation) -> ValidationResult:
        """Validate operation safety before execution.

        Args:
            operation: Operation to validate

        Returns:
            ValidationResult with safety checks
        """
        checks = []
        errors = []
        warnings = []

        # Check source exists for MOVE and MERGE
        if operation.type.value in ["move", "merge"]:
            source_exists = operation.source.exists()
            checks.append(ValidationCheck(
                name="Source exists",
                passed=source_exists,
                message=f"Source: {operation.source}"
            ))
            if not source_exists:
                errors.append(f"Source does not exist: {operation.source}")

        # Check destination doesn't exist for MOVE
        if operation.type.value == "move" and operation.destination:
            dest_exists = operation.destination.exists()
            checks.append(ValidationCheck(
                name="Destination available",
                passed=not dest_exists,
                message=f"Destination: {operation.destination}"
            ))
            if dest_exists:
                errors.append(f"Destination already exists: {operation.destination}")

        # Check not modifying frozen paths
        for frozen_path in self.FROZEN_PATHS:
            if str(operation.source).startswith(frozen_path):
                checks.append(ValidationCheck(
                    name="Frozen path protection",
                    passed=False,
                    message=f"Cannot modify frozen path: {frozen_path}"
                ))
                errors.append(f"Operation would modify frozen path: {frozen_path}")

        passed = len(errors) == 0
        return ValidationResult(
            passed=passed,
            checks=checks,
            errors=errors,
            warnings=warnings
        )

    def validate_post_operation(self, operation: Operation) -> ValidationResult:
        """Validate operation correctness after execution.

        Args:
            operation: Operation that was executed

        Returns:
            ValidationResult with correctness checks
        """
        checks = []
        errors = []
        warnings = []

        # For MOVE: verify destination exists and source doesn't
        if operation.type.value == "move" and operation.destination:
            dest_exists = operation.destination.exists()
            source_exists = operation.source.exists()

            checks.append(ValidationCheck(
                name="Destination created",
                passed=dest_exists,
                message=f"Destination: {operation.destination}"
            ))
            checks.append(ValidationCheck(
                name="Source removed",
                passed=not source_exists,
                message=f"Source: {operation.source}"
            ))

            if not dest_exists:
                errors.append(f"Destination not created: {operation.destination}")
            if source_exists:
                errors.append(f"Source not removed: {operation.source}")

        # For DELETE: verify path doesn't exist
        if operation.type.value == "delete":
            path_exists = operation.source.exists()
            checks.append(ValidationCheck(
                name="Path deleted",
                passed=not path_exists,
                message=f"Path: {operation.source}"
            ))
            if path_exists:
                errors.append(f"Path not deleted: {operation.source}")

        passed = len(errors) == 0
        return ValidationResult(
            passed=passed,
            checks=checks,
            errors=errors,
            warnings=warnings
        )

    def validate_architecture_compliance(self) -> ComplianceReport:
        """Generate full architecture compliance report with percentage.

        Returns:
            ComplianceReport with compliance percentage and violations
        """
        _log.info("Validating architecture compliance...")

        violations = []

        # Validate nucleus structure
        nucleus_result = self.validate_nucleus_structure()
        nucleus_valid = nucleus_result.passed
        violations.extend(nucleus_result.errors)

        # Validate microkernel structure
        microkernel_result = self.validate_microkernel_structure()
        microkernel_valid = microkernel_result.passed
        violations.extend(microkernel_result.errors)

        # Validate organs structure
        organs_result = self.validate_organs_structure()
        organs_valid = organs_result.passed
        violations.extend(organs_result.errors)

        # Validate no misplaced organs
        misplaced_result = self.validate_no_misplaced_organs()
        violations.extend(misplaced_result.errors)

        # Calculate compliance percentage
        total_checks = 4  # nucleus, microkernel, organs, misplaced
        passed_checks = sum([
            nucleus_valid,
            microkernel_valid,
            organs_valid,
            misplaced_result.passed
        ])
        compliance_percentage = (passed_checks / total_checks) * 100

        # Check for deprecated directories
        deprecated_dirs_marked = self._check_deprecated_dirs()

        # Generate recommendations
        recommendations = []
        if not nucleus_valid:
            recommendations.append("Clean up unexpected directories in nucleus/")
        if not microkernel_valid:
            recommendations.append("Consolidate Z-Microkernel directories to core set")
        if not organs_valid:
            recommendations.append("Fix invalid organ directory names")
        if not misplaced_result.passed:
            recommendations.append("Move misplaced D-* directories to organs/")

        report = ComplianceReport(
            compliance_percentage=compliance_percentage,
            nucleus_structure_valid=nucleus_valid,
            microkernel_structure_valid=microkernel_valid,
            organs_structure_valid=organs_valid,
            deprecated_dirs_marked=deprecated_dirs_marked,
            violations=violations,
            recommendations=recommendations
        )

        _log.info(f"Compliance: {compliance_percentage:.1f}% ({len(violations)} violations)")

        return report

    def validate_nucleus_structure(self) -> ValidationResult:
        """Verify nucleus/ contains only allowed directories."""
        nucleus_path = self.root_path / "nucleus"

        if not nucleus_path.exists():
            return ValidationResult(
                passed=False,
                errors=["nucleus/ directory does not exist"]
            )

        actual_dirs = {d.name for d in nucleus_path.iterdir() if d.is_dir()}
        violations = actual_dirs - self.NUCLEUS_ALLOWED_DIRS

        checks = [ValidationCheck(
            name="Nucleus structure (R0-ACT-SYS-AX01)",
            passed=len(violations) == 0,
            message=f"Unexpected directories: {violations}" if violations else "OK"
        )]

        errors = [f"Unexpected directory in nucleus/: {v}" for v in violations]

        return ValidationResult(
            passed=len(violations) == 0,
            checks=checks,
            errors=errors
        )

    def validate_microkernel_structure(self) -> ValidationResult:
        """Verify Z-Microkernel/ contains only core directories."""
        microkernel_path = self.root_path / "nucleus" / "Z-Microkernel"

        if not microkernel_path.exists():
            return ValidationResult(
                passed=False,
                errors=["nucleus/Z-Microkernel/ directory does not exist"]
            )

        actual_dirs = {d.name for d in microkernel_path.iterdir() if d.is_dir()}

        # Allow core dirs + data/ + __pycache__
        allowed = self.MICROKERNEL_CORE_DIRS | {"data", "__pycache__"}
        violations = actual_dirs - allowed

        checks = [ValidationCheck(
            name="Microkernel structure (R0-ACT-SYS-AX02)",
            passed=len(violations) == 0,
            message=f"Unexpected directories: {violations}" if violations else "OK"
        )]

        errors = [f"Unexpected directory in Z-Microkernel/: {v}" for v in violations]

        return ValidationResult(
            passed=len(violations) == 0,
            checks=checks,
            errors=errors
        )

    def validate_organs_structure(self) -> ValidationResult:
        """Verify organs/ contains only D-* directories."""
        organs_path = self.root_path / "organs"

        if not organs_path.exists():
            return ValidationResult(
                passed=False,
                errors=["organs/ directory does not exist"]
            )

        violations = []
        for item in organs_path.iterdir():
            if item.is_dir() and item.name not in {"__pycache__"}:
                if not re.match(self.DOMAIN_ORGAN_PATTERN, item.name):
                    violations.append(item.name)

        checks = [ValidationCheck(
            name="Organs structure (R0-ACT-SYS-AX03)",
            passed=len(violations) == 0,
            message=f"Invalid organ names: {violations}" if violations else "OK"
        )]

        errors = [f"Invalid organ directory name: {v}" for v in violations]

        return ValidationResult(
            passed=len(violations) == 0,
            checks=checks,
            errors=errors
        )

    def validate_no_misplaced_organs(self) -> ValidationResult:
        """Validate no D-* directories exist outside organs/."""
        misplaced = []

        # Check nucleus/organs/ (should not exist or be empty)
        nucleus_organs = self.root_path / "nucleus" / "organs"
        if nucleus_organs.exists():
            for item in nucleus_organs.iterdir():
                if item.is_dir() and re.match(self.DOMAIN_ORGAN_PATTERN, item.name):
                    misplaced.append(str(item.relative_to(self.root_path)))

        checks = [ValidationCheck(
            name="No misplaced organs",
            passed=len(misplaced) == 0,
            message=f"Misplaced organs: {misplaced}" if misplaced else "OK"
        )]

        errors = [f"Organ in wrong location: {m}" for m in misplaced]

        return ValidationResult(
            passed=len(misplaced) == 0,
            checks=checks,
            errors=errors
        )

    def _check_deprecated_dirs(self) -> bool:
        """Check if deprecated directories are properly marked."""
        deprecated_paths = [
            self.root_path / "nucleus" / "Z-Microkernel" / "shared",
        ]

        for path in deprecated_paths:
            if path.exists():
                deprecated_md = path / "DEPRECATED.md"
                if not deprecated_md.exists():
                    return False

        return True
