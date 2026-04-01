# ---
# domain: bin
# layer: test
# status: active
# ---
from __future__ import annotations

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
