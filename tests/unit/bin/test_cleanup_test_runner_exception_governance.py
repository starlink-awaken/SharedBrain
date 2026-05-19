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
# Test Cleanup Test Runner Exception Governance ≡ Test
# 内涵 ≝ {Test, Cleanup, Test, Runner, Exception, Governance}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestCleanupTestRunnerExceptionGovernance)}
# 功能 ⊢ {Test_Cleanup, Cleanup_Test, Test_Init}
# =============================================================================

# ---
# domain: bin
# layer: test
# status: active
# ---

from pathlib import Path
from unittest.mock import patch

import pytest

from bin.devtools.architecture.cleanup_package.test_runner import (
    TestRunner as CleanupPackageTestRunner,
)


class ExternalPytestExecutionError(OSError):
    """OSError raised by an external pytest execution hook."""


def test_execute_pytest_propagates_external_os_error(tmp_path: Path) -> None:
    runner = CleanupPackageTestRunner(root_path=tmp_path)

    with (
        patch(
            "subprocess.run",
            side_effect=ExternalPytestExecutionError("spawn boom"),
        ),
        pytest.raises(ExternalPytestExecutionError, match="spawn boom"),
    ):
        runner._execute_pytest(["python3", "-m", "pytest"])


def test_execute_pytest_wraps_supported_os_error(tmp_path: Path) -> None:
    runner = CleanupPackageTestRunner(root_path=tmp_path)

    with patch("subprocess.run", side_effect=OSError("spawn failed")):
        result = runner._execute_pytest(["python3", "-m", "pytest"])

    assert result.passed is False
    assert result.failed_tests == 0
    assert result.failures[0].error == "Failed to execute tests: spawn failed"
