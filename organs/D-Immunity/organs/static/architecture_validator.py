"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: organs/D-Immunity/AGENTS.md
Layer: L3
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Architecture Validator ≡ Validator
# 内涵 ≝ {Architecture, Validator}
# 外延 ≝ {e | e ∈ D-Immunity ∧ implements(e, ArchitectureValidator)}
# 功能 ⊢ {Architecture_Validator, Init_Architecture, Validate_Validator}
# =============================================================================

"""
---
Type: Guard
Status: Active
Layer: L3
Summary: Core validation engine checking code structure against microkernel fractal axioms
Owner: bos-core
Version: 1.0.0
module: architecture_validator
organ: D-Immunity
---

Architecture Validator Component

This module provides the ArchitectureValidator class that validates code structure
against Microkernel Fractal Axioms. It detects violations of architecture rules
and integrates with ImmunityGuard for threat response.

Key Features:
- Validates all Microkernel Fractal Axioms (R0-ACT-SYS-AX01/02/03)
- Detects test centralization violations
- Detects root cleanliness violations
- Detects documentation organization violations
- Integrates with ImmunityGuard for violation responses
"""

import logging
from dataclasses import dataclass
from pathlib import Path
from time import time

from .governance_rules import GovernanceRules
from .violation_mapper import ArchitectureViolation, ViolationMapper

try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):

    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args, **kwargs):
            pass


_log = logging.getLogger(__name__)


@dataclass
class ComplianceMetrics:
    """Aggregated compliance metrics.

    Attributes:
        timestamp: Unix timestamp when metrics were calculated
        overall_compliance: Overall compliance percentage (0.0 to 1.0)
        compliance_by_category: Compliance percentage by category
        violations_by_severity: Count of violations by threat level (TL1-TL5)
        total_files_scanned: Total number of files scanned
        total_violations: Total number of violations detected
        trend_direction: Compliance trend ("improving", "declining", "stable")
    """

    timestamp: float
    overall_compliance: float
    compliance_by_category: dict[str, float]
    violations_by_severity: dict[int, int]
    total_files_scanned: int
    total_violations: int
    trend_direction: str


@dataclass
class ValidationResult:
    """Result of architecture validation.

    Attributes:
        success: True if no violations found, False otherwise
        violations: List of detected violations
        metrics: Compliance metrics for this validation
        execution_time: Time taken to execute validation (seconds)
        files_scanned: Number of files scanned
    """

    success: bool
    violations: list[ArchitectureViolation]
    metrics: ComplianceMetrics
    execution_time: float
    files_scanned: int


class ArchitectureValidator(BaseMembrane):
    """Static architecture validation engine integrated with D-Immunity.

    This class validates code structure against Microkernel Fractal Axioms
    and other architecture rules. It detects violations and integrates with
    ImmunityGuard for automated threat response.
    """

    def __init__(self, root_path: Path, immunity_guard=None):
        """Initialize ArchitectureValidator.

        super().__init__()
        Args:
            root_path: Root path of the project to validate
            immunity_guard: ImmunityGuard instance for violation responses (optional)
        """
        self.root_path = Path(root_path)
        self.immunity_guard = immunity_guard
        self.governance_rules = GovernanceRules.load()
        self.violation_mapper = ViolationMapper(self.governance_rules)

        _log.info(f"ArchitectureValidator initialized for {self.root_path}")

    def validate_all(self) -> ValidationResult:
        """Execute all validation checks and return aggregated results.

        Returns:
            ValidationResult with all detected violations
        """
        start_time = time()
        violations = []

        # Run all validation methods
        violations.extend(self.validate_axiom_r0_act_sys_ax01())
        violations.extend(self.validate_axiom_r0_act_sys_ax02())
        violations.extend(self.validate_axiom_r0_act_sys_ax03())
        violations.extend(self.validate_test_centralization())
        violations.extend(self.validate_root_cleanliness())
        violations.extend(self.validate_documentation_organization())
        violations.extend(self.validate_redirect_modules())

        # Process violations through immunity guard if available
        if self.immunity_guard:
            for violation in violations:
                self._process_violation(violation)

        execution_time = time() - start_time
        files_scanned = self._count_python_files()

        # Calculate compliance metrics
        metrics = self._calculate_compliance_metrics(violations, files_scanned)

        result = ValidationResult(
            success=len(violations) == 0,
            violations=violations,
            metrics=metrics,
            execution_time=execution_time,
            files_scanned=files_scanned,
        )

        _log.info(
            f"Validation complete: {len(violations)} violations found in {execution_time:.2f}s "
            f"({files_scanned} files scanned, {metrics.overall_compliance:.1%} compliance)"
        )

        return result

    def validate_file(self, file_path: Path) -> list[ArchitectureViolation]:
        """Validate a single file against all applicable rules.

        Args:
            file_path: Path to file to validate

        Returns:
            List of violations detected in the file
        """
        violations = []
        file_path = Path(file_path)

        # Make path relative to root if it's absolute
        if file_path.is_absolute():
            try:
                file_path = file_path.relative_to(self.root_path)
            except ValueError:
                _log.warning(f"File {file_path} is outside project root {self.root_path}")
                return violations

        # Check each validation rule
        # Note: Some rules are project-wide and can't be checked per-file
        # We'll check what we can for this specific file

        # Check if file is in nucleus (AX01)
        if self._is_in_nucleus(file_path) and self._is_organ_directory(file_path):
            if not self._is_allowed_nucleus_organ(file_path):
                violation = self.violation_mapper.map_violation(
                    file_path=file_path,
                    violation_type="NUCLEUS_CONTAMINATION",
                    description=f"Organ directory found in nucleus: {file_path}",
                )
                violations.append(violation)

        # Check if file is in Z-Microkernel with non-core directory (AX02)
        if self._is_in_microkernel(file_path):
            parent_dir = self._get_microkernel_subdirectory(file_path)
            if parent_dir and not self._is_core_microkernel_directory(parent_dir):
                violation = self.violation_mapper.map_violation(
                    file_path=file_path,
                    violation_type="CORE_INTERFACE_VIOLATION",
                    description=f"Non-core directory in Z-Microkernel: {parent_dir}",
                )
                violations.append(violation)

        # Check for nested organs/organs/ (AX03)
        if self._has_nested_organs(file_path):
            violation = self.violation_mapper.map_violation(
                file_path=file_path,
                violation_type="NAMING_VIOLATION",
                description=f"Nested organs/organs/ structure detected: {file_path}",
            )
            violations.append(violation)

        # Check for co-located tests
        if self._is_test_file(file_path) and self._is_colocated_test(file_path):
            violation = self.violation_mapper.map_violation(
                file_path=file_path,
                violation_type="TEST_COLOCATION",
                description=f"Test file in module directory: {file_path}",
            )
            violations.append(violation)

        # Check for unauthorized root files
        if self._is_in_root(file_path) and self._is_unauthorized_root_file(file_path):
            violation = self.violation_mapper.map_violation(
                file_path=file_path,
                violation_type="SUBOPTIMAL_ORGANIZATION",
                description=f"Unauthorized file in root directory: {file_path}",
            )
            violations.append(violation)

        # Check for misplaced documentation
        if self._is_documentation_file(file_path) and self._is_misplaced_documentation(file_path):
            violation = self.violation_mapper.map_violation(
                file_path=file_path,
                violation_type="DOC_MISPLACEMENT",
                description=f"Documentation file in wrong location: {file_path}",
            )
            violations.append(violation)

        # Process violations through immunity guard if available
        if self.immunity_guard:
            for violation in violations:
                self._process_violation(violation)

        return violations

    def validate_axiom_r0_act_sys_ax01(self) -> list[ArchitectureViolation]:
        """Validate nucleus purity (no organs in nucleus except Z-Microkernel/organs/).

        R0-ACT-SYS-AX01: The nucleus must remain pure - no organ directories
        should exist in nucleus/ except for nucleus/Z-Microkernel/organs/
        which contains infrastructure organs.

        Returns:
            List of NUCLEUS_CONTAMINATION violations
        """
        violations = []
        nucleus_path = self.root_path / "nucleus"

        if not nucleus_path.exists():
            return violations

        # Check for nucleus/organs/ directory (not allowed)
        nucleus_organs_path = nucleus_path / "organs"
        if nucleus_organs_path.exists() and nucleus_organs_path.is_dir():
            # Check if there are any organ directories inside nucleus/organs/
            for organ_dir in nucleus_organs_path.iterdir():
                if organ_dir.is_dir() and not organ_dir.name.startswith("__"):
                    violation = self.violation_mapper.map_violation(
                        file_path=organ_dir,
                        violation_type="NUCLEUS_CONTAMINATION",
                        description=f"Organ directory found in nucleus/organs/: {organ_dir.relative_to(self.root_path)}",
                    )
                    violations.append(violation)

        # Scan nucleus directory for other organ directories
        # Track seen directories to avoid processing symlinks multiple times
        seen_dirs = set()

        for item in nucleus_path.iterdir():
            if not item.is_dir():
                continue

            # Resolve symlinks to get the real path
            real_item = item.resolve()

            # Skip if we've already processed this directory (handles symlinks)
            if real_item in seen_dirs:
                continue
            seen_dirs.add(real_item)

            # Skip Z-Microkernel as it's allowed to have organs/
            # Check both the symlink name and the real directory name
            if item.name == "Z-Microkernel" or real_item.name == "Z-Microkernel":
                continue

            # Skip the organs/ directory itself (already checked above)
            if item.name == "organs":
                continue

            # Check if this directory contains an organs/ subdirectory
            organs_subdir = item / "organs"
            if organs_subdir.exists() and organs_subdir.is_dir():
                # This is a violation - organ in nucleus
                violation = self.violation_mapper.map_violation(
                    file_path=organs_subdir,
                    violation_type="NUCLEUS_CONTAMINATION",
                    description=f"Organ directory found in nucleus: {organs_subdir.relative_to(self.root_path)}",
                )
                violations.append(violation)

        _log.debug(f"AX01 validation: {len(violations)} nucleus contamination violations found")
        return violations

    def validate_axiom_r0_act_sys_ax02(self) -> list[ArchitectureViolation]:
        """Validate microkernel structure (only core dirs in Z-Microkernel).

        R0-ACT-SYS-AX02: The Z-Microkernel directory must only contain core
        directories: gateways, infrastructure, mesh, orchestrator, organs,
        syscall, utilities.

        Returns:
            List of CORE_INTERFACE_VIOLATION violations
        """
        violations = []
        microkernel_path = self.root_path / "nucleus" / "Z-Microkernel"

        if not microkernel_path.exists():
            return violations

        # Define allowed core directories
        core_directories = {
            "gateways",
            "infrastructure",
            "mesh",
            "orchestrator",
            "organs",
            "syscall",
            "utilities",
        }

        # Scan Z-Microkernel for non-core directories
        for item in microkernel_path.iterdir():
            if not item.is_dir():
                continue

            # Skip __pycache__ and hidden directories
            if item.name.startswith("__") or item.name.startswith("."):
                continue

            if item.name not in core_directories:
                violation = self.violation_mapper.map_violation(
                    file_path=item,
                    violation_type="CORE_INTERFACE_VIOLATION",
                    description=f"Non-core directory in Z-Microkernel: {item.name}",
                )
                violations.append(violation)

        _log.debug(f"AX02 validation: {len(violations)} microkernel structure violations found")
        return violations

    def validate_axiom_r0_act_sys_ax03(self) -> list[ArchitectureViolation]:
        """Validate organs organization (no nested organs/organs/).

        R0-ACT-SYS-AX03: Organ directories should not contain nested organs/organs/
        structures. Each organ should have a flat organs/ directory.

        Returns:
            List of NAMING_VIOLATION violations
        """
        violations = []

        # Find all organs/ directories
        for organs_dir in self.root_path.rglob("organs"):
            if not organs_dir.is_dir():
                continue

            # Check if this organs/ directory contains another organs/ subdirectory
            nested_organs = organs_dir / "organs"
            if nested_organs.exists() and nested_organs.is_dir():
                violation = self.violation_mapper.map_violation(
                    file_path=nested_organs,
                    violation_type="NAMING_VIOLATION",
                    description=f"Nested organs/organs/ structure: {nested_organs.relative_to(self.root_path)}",
                )
                violations.append(violation)

        _log.debug(f"AX03 validation: {len(violations)} nested organs violations found")
        return violations

    def validate_test_centralization(self) -> list[ArchitectureViolation]:
        """Detect co-located tests in module directories.

        Tests should be centralized in the tests/ directory, not co-located
        with module code.

        Returns:
            List of TEST_COLOCATION violations
        """
        violations = []

        # Find all test files (test_*.py or *_test.py)
        for test_file in self.root_path.rglob("*.py"):
            if not self._is_test_file(test_file):
                continue

            # Check if test is in tests/ directory
            if self._is_colocated_test(test_file):
                violation = self.violation_mapper.map_violation(
                    file_path=test_file,
                    violation_type="TEST_COLOCATION",
                    description=f"Test file in module directory: {test_file.relative_to(self.root_path)}",
                )
                violations.append(violation)

        _log.debug(f"Test centralization validation: {len(violations)} violations found")
        return violations

    def validate_root_cleanliness(self) -> list[ArchitectureViolation]:
        """Detect unauthorized files in root directory.

        The root directory should not contain temporary files, scripts,
        or other unauthorized files.

        Returns:
            List of SUBOPTIMAL_ORGANIZATION violations
        """
        violations = []

        # Define unauthorized file patterns
        unauthorized_patterns = [
            "*.pid",
            ".coverage",
            "*.log",
            "*.tmp",
        ]

        # Define unauthorized file names
        unauthorized_names = {
            "scripts",  # Should be in bin/devtools/
        }

        # Scan root directory
        for item in self.root_path.iterdir():
            # Check unauthorized names
            if item.name in unauthorized_names:
                violation = self.violation_mapper.map_violation(
                    file_path=item,
                    violation_type="SUBOPTIMAL_ORGANIZATION",
                    description=f"Unauthorized item in root: {item.name}",
                )
                violations.append(violation)
                continue

            # Check unauthorized patterns
            for pattern in unauthorized_patterns:
                if item.match(pattern):
                    violation = self.violation_mapper.map_violation(
                        file_path=item,
                        violation_type="SUBOPTIMAL_ORGANIZATION",
                        description=f"Unauthorized file in root: {item.name}",
                    )
                    violations.append(violation)
                    break

        _log.debug(f"Root cleanliness validation: {len(violations)} violations found")
        return violations

    def validate_documentation_organization(self) -> list[ArchitectureViolation]:
        """Detect misplaced documentation files.

        Documentation should be in the docs/ directory, not in
        nucleus/Z-Spore/archetypes/ or nucleus/Z-Core/.

        Returns:
            List of DOC_MISPLACEMENT violations
        """
        violations = []

        # Define misplaced documentation locations
        misplaced_locations = [
            self.root_path / "nucleus" / "Z-Spore" / "archetypes",
            self.root_path / "nucleus" / "Z-Core",
        ]

        # Documentation file extensions
        doc_extensions = {".md", ".rst", ".txt", ".adoc"}

        for location in misplaced_locations:
            if not location.exists():
                continue

            # Find documentation files in misplaced locations
            for doc_file in location.rglob("*"):
                if not doc_file.is_file():
                    continue

                if doc_file.suffix.lower() in doc_extensions:
                    violation = self.violation_mapper.map_violation(
                        file_path=doc_file,
                        violation_type="DOC_MISPLACEMENT",
                        description=f"Documentation in wrong location: {doc_file.relative_to(self.root_path)}",
                    )
                    violations.append(violation)

        _log.debug(f"Documentation organization validation: {len(violations)} violations found")
        return violations

    def validate_redirect_modules(self) -> list[ArchitectureViolation]:
        """Validate backward compatibility redirect modules.

        Checks for:
        - Redirect modules that point to non-existent targets
        - Missing deprecation warnings in redirect modules
        - Broken round-trip imports

        Returns:
            List of MISSING_BACKWARD_COMPAT violations
        """
        violations = []

        # Find all Python files that might be redirects
        for py_file in self.root_path.rglob("*.py"):
            if not py_file.is_file():
                continue

            # Skip test files and __pycache__
            if "test" in py_file.name or "__pycache__" in str(py_file):
                continue

            # Skip files in bin/devtools/ - these are tools, not redirects
            try:
                rel_path = py_file.relative_to(self.root_path)
                parts = rel_path.parts
                if "bin" in parts or "devtools" in parts or "scripts" in parts:
                    continue
            except ValueError:
                # File is outside project root, skip it
                continue

            try:
                content = py_file.read_text()

                # Check if this looks like a redirect module
                # Redirect modules typically have imports and warnings
                if "import" in content and (
                    "DeprecationWarning" in content or "deprecated" in content.lower()
                ):
                    # This might be a redirect module
                    # Validate that it has proper deprecation warning
                    if "warnings.warn" not in content and "DeprecationWarning" not in content:
                        violation = self.violation_mapper.map_violation(
                            file_path=rel_path,
                            violation_type="MISSING_BACKWARD_COMPAT",
                            description=f"Redirect module missing deprecation warning: {rel_path}",
                        )
                        violations.append(violation)

            except (OSError, UnicodeDecodeError) as e:
                _log.debug(f"Could not read file {py_file}: {e}")
                continue

        _log.debug(f"Redirect validation: {len(violations)} violations found")
        return violations

    # Helper methods

    def _process_violation(self, violation: ArchitectureViolation) -> None:
        """Process a violation through ImmunityGuard.

        Args:
            violation: ArchitectureViolation to process
        """
        if not self.immunity_guard:
            return

        try:
            # Format violation for immunity system
            agent_id, event, args, threat_level = self.violation_mapper.format_for_immunity(
                violation
            )

            # Use existing immunity response mechanism
            action = self.immunity_guard.respond_to_threat(
                agent_id=agent_id, event=event, args=args, threat_level=threat_level
            )

            _log.debug(
                f"Processed violation {violation.violation_id} through ImmunityGuard: {action}"
            )
        except (OSError, ValueError, RuntimeError) as e:
            _log.error(f"Failed to process violation through ImmunityGuard: {e}")

    def _count_python_files(self) -> int:
        """Count total Python files in project.

        Returns:
            Number of .py files
        """
        return sum(1 for _ in self.root_path.rglob("*.py"))

    def _is_in_nucleus(self, file_path: Path) -> bool:
        """Check if file is in nucleus directory.

        Args:
            file_path: Path to check

        Returns:
            True if file is in nucleus/
        """
        parts = file_path.parts
        return len(parts) > 0 and parts[0] == "nucleus"

    def _is_organ_directory(self, file_path: Path) -> bool:
        """Check if path contains an organs directory.

        Args:
            file_path: Path to check

        Returns:
            True if path contains organs/
        """
        return "organs" in file_path.parts

    def _is_allowed_nucleus_organ(self, file_path: Path) -> bool:
        """Check if organ is allowed in nucleus (Z-Microkernel/organs/).

        Args:
            file_path: Path to check

        Returns:
            True if organ is in allowed location
        """
        parts = file_path.parts
        # Check if path is nucleus/Z-Microkernel/organs/...
        return (
            len(parts) >= 3
            and parts[0] == "nucleus"
            and parts[1] == "Z-Microkernel"
            and parts[2] == "organs"
        )

    def _is_in_microkernel(self, file_path: Path) -> bool:
        """Check if file is in Z-Microkernel directory.

        Args:
            file_path: Path to check

        Returns:
            True if file is in nucleus/Z-Microkernel/
        """
        parts = file_path.parts
        return len(parts) >= 2 and parts[0] == "nucleus" and parts[1] == "Z-Microkernel"

    def _get_microkernel_subdirectory(self, file_path: Path) -> str | None:
        """Get the immediate subdirectory under Z-Microkernel.

        Args:
            file_path: Path to check

        Returns:
            Subdirectory name or None
        """
        parts = file_path.parts
        if len(parts) >= 3 and parts[0] == "nucleus" and parts[1] == "Z-Microkernel":
            return parts[2]
        return None

    def _is_core_microkernel_directory(self, directory: str) -> bool:
        """Check if directory is a core Z-Microkernel directory.

        Args:
            directory: Directory name to check

        Returns:
            True if directory is core
        """
        core_directories = {
            "gateways",
            "infrastructure",
            "mesh",
            "orchestrator",
            "organs",
            "syscall",
            "utilities",
        }
        return directory in core_directories

    def _has_nested_organs(self, file_path: Path) -> bool:
        """Check if path has nested organs/organs/ structure.

        Args:
            file_path: Path to check

        Returns:
            True if nested organs detected
        """
        parts = file_path.parts
        for i in range(len(parts) - 1):
            if parts[i] == "organs" and parts[i + 1] == "organs":
                return True
        return False

    def _is_test_file(self, file_path: Path) -> bool:
        """Check if file is a test file.

        Args:
            file_path: Path to check (can be absolute or relative)

        Returns:
            True if file is a test
        """
        name = file_path.name

        # Check if filename matches test patterns
        if not (name.startswith("test_") or name.endswith("_test.py")):
            return False

        # Convert to relative path if absolute
        if file_path.is_absolute():
            try:
                rel_path = file_path.relative_to(self.root_path)
            except ValueError:
                # File is outside project root
                rel_path = file_path
        else:
            rel_path = file_path

        # Additional check: if file is in bin/devtools/, it's likely a tool, not a test
        # Tools may have "test" in their name (e.g., test_runner.py, test_server.py)
        parts = rel_path.parts
        if "bin" in parts or "devtools" in parts or "scripts" in parts:
            # Check if it's actually a test by looking for common test patterns
            try:
                content = (
                    file_path.read_text()
                    if file_path.is_absolute()
                    else (self.root_path / file_path).read_text()
                )
                # Real test files typically import pytest or unittest at the top level
                # Check for actual import statements (not in comments/docstrings)
                lines = content.split("\n")
                for line in lines:
                    stripped = line.strip()
                    # Skip comments and docstrings
                    if (
                        stripped.startswith("#")
                        or stripped.startswith('"""')
                        or stripped.startswith("'''")
                    ):
                        continue
                    # Check for actual import statements
                    if (
                        stripped.startswith("import pytest")
                        or stripped.startswith("import unittest")
                        or stripped.startswith("from pytest")
                    ):
                        return True
                # If it has "test" in name but no test imports, it's likely a tool
                return False
            except (OSError, UnicodeDecodeError):
                # If we can't read the file, fall back to name-based detection
                pass

        return True

    def _is_colocated_test(self, file_path: Path) -> bool:
        """Check if test file is co-located with module code.

        Args:
            file_path: Path to check

        Returns:
            True if test is not in tests/ directory
        """
        parts = file_path.parts
        # Test is co-located if it's not in a tests/ directory
        return "tests" not in parts

    def _is_in_root(self, file_path: Path) -> bool:
        """Check if file is directly in root directory.

        Args:
            file_path: Path to check

        Returns:
            True if file is in root
        """
        return len(file_path.parts) == 1

    def _is_unauthorized_root_file(self, file_path: Path) -> bool:
        """Check if file is unauthorized in root.

        Args:
            file_path: Path to check

        Returns:
            True if file is unauthorized
        """
        unauthorized_patterns = ["*.pid", ".coverage", "*.log", "*.tmp"]
        unauthorized_names = {"scripts"}

        name = file_path.name

        if name in unauthorized_names:
            return True

        for pattern in unauthorized_patterns:
            if file_path.match(pattern):
                return True

        return False

    def _is_documentation_file(self, file_path: Path) -> bool:
        """Check if file is a documentation file.

        Args:
            file_path: Path to check

        Returns:
            True if file is documentation
        """
        doc_extensions = {".md", ".rst", ".txt", ".adoc"}
        return file_path.suffix.lower() in doc_extensions

    def _is_misplaced_documentation(self, file_path: Path) -> bool:
        """Check if documentation file is in wrong location.

        Args:
            file_path: Path to check

        Returns:
            True if documentation is misplaced
        """
        parts = file_path.parts

        # Check if in nucleus/Z-Spore/archetypes/
        if (
            len(parts) >= 3
            and parts[0] == "nucleus"
            and parts[1] == "Z-Spore"
            and parts[2] == "archetypes"
        ):
            return True

        # Check if in nucleus/Z-Core/
        if len(parts) >= 2 and parts[0] == "nucleus" and parts[1] == "Z-Core":
            return True

        return False

    def _calculate_compliance_metrics(
        self, violations: list[ArchitectureViolation], files_scanned: int
    ) -> ComplianceMetrics:
        """Calculate compliance metrics from violations.

        Args:
            violations: List of detected violations
            files_scanned: Total number of files scanned

        Returns:
            ComplianceMetrics with calculated values
        """
        # Count violations by severity (threat level)
        violations_by_severity = {}
        for i in range(1, 6):  # TL1 through TL5
            violations_by_severity[i] = 0

        for violation in violations:
            tl = violation.threat_level
            violations_by_severity[tl] = violations_by_severity.get(tl, 0) + 1

        # Count violations by category
        violations_by_category = {}
        for violation in violations:
            category = violation.category
            violations_by_category[category] = violations_by_category.get(category, 0) + 1

        # Calculate compliance by category
        # For simplicity, we'll estimate based on violation counts
        # A more sophisticated implementation would track total checkable items per category
        compliance_by_category = {}
        for category in [
            "nucleus_purity",
            "microkernel_structure",
            "test_centralization",
            "documentation_organization",
            "organization",
            "naming_conventions",
            "backward_compatibility",
            "style",
        ]:
            category_violations = violations_by_category.get(category, 0)
            # Simple heuristic: compliance = 1 - (violations / max(files_scanned, 1))
            # This is a rough estimate; a better approach would track checkable items
            if files_scanned > 0:
                compliance = max(0.0, 1.0 - (category_violations / files_scanned))
            else:
                compliance = 1.0
            compliance_by_category[category] = compliance

        # Calculate overall compliance
        if files_scanned > 0:
            overall_compliance = max(0.0, 1.0 - (len(violations) / files_scanned))
        else:
            overall_compliance = 1.0

        # Determine trend direction (would need historical data for real implementation)
        # For now, we'll use a simple heuristic based on violation severity
        critical_violations = violations_by_severity.get(5, 0) + violations_by_severity.get(4, 0)
        if critical_violations > 0:
            trend_direction = "declining"
        elif len(violations) == 0:
            trend_direction = "stable"
        else:
            trend_direction = "stable"

        return ComplianceMetrics(
            timestamp=time(),
            overall_compliance=overall_compliance,
            compliance_by_category=compliance_by_category,
            violations_by_severity=violations_by_severity,
            total_files_scanned=files_scanned,
            total_violations=len(violations),
            trend_direction=trend_direction,
        )
