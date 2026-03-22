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
# Test Runner ≡ Test
# 内涵 ≝ {Test, Runner}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, TestRunner)}
# 功能 ⊢ {Test_Runner, Init_Test, Validate_Runner}
# =============================================================================

"""
---
Type: Module
Status: Active
Version: 1.0.0
Owner: '@Architect'
Layer: Scripts
Summary: 'Test suite execution and result parsing for architecture cleanup'
---

Test runner for executing pytest test suites and parsing results.
"""

import logging
import re
import subprocess
from datetime import datetime
from pathlib import Path

from .models import TestFailure, TestResult

_log = logging.getLogger(__name__)

_TEST_RUNNER_EXECUTION_ERRORS = (
    OSError,
    RuntimeError,
    TypeError,
    ValueError,
    subprocess.SubprocessError,
)
_TEST_RUNNER_SUPPORTED_ERROR_MODULE_PREFIXES = (
    "bin.devtools.architecture.cleanup_package.test_runner",
    "builtins",
    "subprocess",
)


def _is_supported_test_runner_error(exc: BaseException) -> bool:
    module_name = type(exc).__module__
    return any(
        module_name == prefix or module_name.startswith(f"{prefix}.")
        for prefix in _TEST_RUNNER_SUPPORTED_ERROR_MODULE_PREFIXES
    )


class TestRunner:
    """Executes test suite and parses results per AGENTS.md specifications."""

    def __init__(self, root_path: Path | None = None):
        """
        Initialize test runner.

        Args:
            root_path: Root path of the repository (defaults to current directory)
        """
        self.root_path = root_path or Path.cwd()
        _log.info(f"TestRunner initialized with root path: {self.root_path}")

    def run_full_suite(self) -> TestResult:
        """
        Run complete test suite as specified in AGENTS.md.

        Returns:
            TestResult with combined results from integration and unit tests
        """
        _log.info("Running full test suite")

        # Step 1: Run synapse integration tests (must pass 18 tests)
        integration_result = self.run_integration_tests()
        if not integration_result.passed:
            _log.error("Integration tests failed, skipping unit tests")
            return integration_result

        # Step 2: Run broader unit tests
        unit_result = self.run_unit_tests()

        # Combine results
        combined = TestResult(
            passed=integration_result.passed and unit_result.passed,
            total_tests=integration_result.total_tests + unit_result.total_tests,
            passed_tests=integration_result.passed_tests + unit_result.passed_tests,
            failed_tests=integration_result.failed_tests + unit_result.failed_tests,
            skipped_tests=integration_result.skipped_tests + unit_result.skipped_tests,
            duration=integration_result.duration + unit_result.duration,
            failures=integration_result.failures + unit_result.failures
        )

        _log.info(
            f"Full test suite completed: {combined.passed_tests}/{combined.total_tests} passed "
            f"in {combined.duration:.1f}s"
        )

        return combined

    def run_integration_tests(self) -> TestResult:
        """
        Run synapse integration tests (must show 18 passed).

        Per AGENTS.md:
        python3 -m pytest tests/unit/nucleus/Z-Microkernel/organs/test_synapse_integration.py -q --timeout=30

        Returns:
            TestResult with integration test results
        """
        _log.info("Running synapse integration tests (expecting 18 tests)")

        cmd = [
            "python3", "-m", "pytest",
            "tests/unit/nucleus/Z-Microkernel/organs/test_synapse_integration.py",
            "-q",
            "--timeout=30"
        ]

        return self._execute_pytest(cmd, expected_count=18)

    def run_unit_tests(self) -> TestResult:
        """
        Run all unit tests in tests/unit/nucleus/ and tests/unit/organs/.

        Per AGENTS.md:
        python3 -m pytest tests/unit/nucleus/ tests/unit/organs/ -q --timeout=60 \\
          --continue-on-collection-errors \\
          --ignore=tests/unit/nucleus/Z-Microkernel/organs/test_health_check.py \\
          --ignore=tests/unit/organs/D-Memory/nks

        Returns:
            TestResult with unit test results
        """
        _log.info("Running unit tests")

        cmd = [
            "python3", "-m", "pytest",
            "tests/unit/nucleus/",
            "tests/unit/organs/",
            "-q",
            "--timeout=60",
            "--continue-on-collection-errors",
            "--ignore=tests/unit/nucleus/Z-Microkernel/organs/test_health_check.py",
            "--ignore=tests/unit/organs/D-Memory/nks"
        ]

        return self._execute_pytest(cmd)

    def _execute_pytest(
        self,
        cmd: list[str],
        expected_count: int | None = None
    ) -> TestResult:
        """
        Execute pytest command and parse results.

        Args:
            cmd: Pytest command to execute
            expected_count: Expected number of passed tests (for validation)

        Returns:
            TestResult with parsed test execution results
        """
        start_time = datetime.now()

        try:
            _log.debug(f"Executing: {' '.join(cmd)}")

            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300,  # 5 minute timeout
                cwd=self.root_path
            )

            duration = (datetime.now() - start_time).total_seconds()

            # Parse pytest output
            output = result.stdout + result.stderr
            _log.debug(f"Pytest output:\n{output}")

            # Parse test results
            parsed_result = self.parse_test_output(output)
            parsed_result.duration = duration

            # Validate expected count if provided
            if expected_count and parsed_result.passed_tests != expected_count:
                _log.error(
                    f"Expected {expected_count} passed tests, got {parsed_result.passed_tests}"
                )
                parsed_result.passed = False
                parsed_result.failures.append(
                    TestFailure(
                        test_name="Integration test count validation",
                        error=f"Expected {expected_count} passed, got {parsed_result.passed_tests}"
                    )
                )

            # Check return code
            if result.returncode != 0 and parsed_result.failed_tests == 0:
                _log.warning(f"Pytest returned non-zero exit code: {result.returncode}")
                parsed_result.passed = False
                parsed_result.failures.append(
                    TestFailure(
                        test_name="Test execution",
                        error=f"Pytest exited with code {result.returncode}"
                    )
                )

            return parsed_result

        except subprocess.TimeoutExpired:
            _log.error("Test suite timed out after 5 minutes")
            return TestResult(
                passed=False,
                total_tests=0,
                passed_tests=0,
                failed_tests=0,
                skipped_tests=0,
                duration=300.0,
                failures=[
                    TestFailure(
                        test_name="Test execution",
                        error="Test suite timed out after 5 minutes"
                    )
                ]
            )
        except _TEST_RUNNER_EXECUTION_ERRORS as e:
            if not _is_supported_test_runner_error(e):
                raise
            _log.error(f"Failed to execute tests: {e}")
            return TestResult(
                passed=False,
                total_tests=0,
                passed_tests=0,
                failed_tests=0,
                skipped_tests=0,
                duration=(datetime.now() - start_time).total_seconds(),
                failures=[
                    TestFailure(
                        test_name="Test execution",
                        error=f"Failed to execute tests: {str(e)}"
                    )
                ]
            )

    def parse_test_output(self, output: str) -> TestResult:
        """
        Parse pytest output to extract pass/fail counts.

        Pytest output format examples:
        - "18 passed in 2.34s"
        - "156 passed, 2 failed in 5.67s"
        - "100 passed, 5 skipped in 3.45s"
        - "50 passed, 2 failed, 3 skipped in 4.56s"

        Args:
            output: Raw pytest output text

        Returns:
            TestResult with parsed counts and failures
        """
        # Extract test counts using regex
        # Format: "X passed, Y failed, Z skipped in Xs"
        match = re.search(
            r"(\d+) passed(?:, (\d+) failed)?(?:, (\d+) skipped)?",
            output
        )

        if match:
            passed = int(match.group(1))
            failed = int(match.group(2) or 0)
            skipped = int(match.group(3) or 0)
            total = passed + failed + skipped

            # Parse failures if any
            failures = self._parse_failures(output) if failed > 0 else []

            return TestResult(
                passed=(failed == 0),
                total_tests=total,
                passed_tests=passed,
                failed_tests=failed,
                skipped_tests=skipped,
                duration=0.0,  # Will be set by caller
                failures=failures
            )

        # Failed to parse output
        _log.warning(f"Failed to parse pytest output: {output[:500]}")
        return TestResult(
            passed=False,
            total_tests=0,
            passed_tests=0,
            failed_tests=0,
            skipped_tests=0,
            duration=0.0,
            failures=[
                TestFailure(
                    test_name="Test output parsing",
                    error=f"Failed to parse pytest output: {output[:200]}"
                )
            ]
        )

    def _parse_failures(self, output: str) -> list[TestFailure]:
        """
        Parse test failures from pytest output.

        Looks for patterns like:
        - "FAILED test_file.py::test_name - AssertionError: message"
        - "FAILED test_file.py::TestClass::test_method - Error message"

        Args:
            output: Raw pytest output text

        Returns:
            List of TestFailure objects
        """
        failures = []

        # Look for FAILED test_file.py::test_name - error message
        for match in re.finditer(r"FAILED (.*?) - (.*?)(?:\n|$)", output):
            failures.append(
                TestFailure(
                    test_name=match.group(1),
                    error=match.group(2).strip()
                )
            )

        return failures
