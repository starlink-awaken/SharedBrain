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
# Test Tutorial Questions Exception Governance ≡ Test
# 内涵 ≝ {Test, Tutorial, Questions, Exception, Governance}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestTutorialQuestionsExceptionGovernance)}
# 功能 ⊢ {Test_Tutorial, Tutorial_Questions, Questions_Init}
# =============================================================================

# ---
# domain: bin
# layer: test
# status: active
# ---

import subprocess
from unittest.mock import patch

import pytest

from bin.bos_cli.questions import _step_check_status, _step_run_doctor


class ExternalStatusStepError(RuntimeError):
    """Runtime error raised by an external status integration."""


class ExternalDoctorStepError(RuntimeError):
    """Runtime error raised by an external doctor integration."""


def test_step_check_status_propagates_external_runtime_error() -> None:
    with (
        patch(
            "bin.bos_cli.status.collect_system_status",
            side_effect=ExternalStatusStepError("status boom"),
        ),
        patch("bin.bos_cli.status._render_status_text"),
        patch("subprocess.run") as run_mock,
        pytest.raises(ExternalStatusStepError, match="status boom"),
    ):
        _step_check_status()

    run_mock.assert_not_called()


def test_step_check_status_wraps_supported_runtime_error(
    capsys: pytest.CaptureFixture[str],
) -> None:
    with (
        patch(
            "bin.bos_cli.status.collect_system_status",
            side_effect=RuntimeError("status warning"),
        ),
        patch("bin.bos_cli.status._render_status_text"),
        patch(
            "subprocess.run",
            return_value=subprocess.CompletedProcess(
                args=["python3", "-m", "bin.bos_cli.main", "status"],
                returncode=0,
                stdout="fallback status\n",
            ),
        ),
    ):
        assert _step_check_status() is True

    assert "fallback status" in capsys.readouterr().out


def test_step_run_doctor_propagates_external_runtime_error() -> None:
    with (
        patch(
            "bin.bos_cli.doctor.handle_doctor",
            side_effect=ExternalDoctorStepError("doctor boom"),
        ),
        patch("subprocess.run") as run_mock,
        pytest.raises(ExternalDoctorStepError, match="doctor boom"),
    ):
        _step_run_doctor()

    run_mock.assert_not_called()


def test_step_run_doctor_wraps_supported_runtime_error(
    capsys: pytest.CaptureFixture[str],
) -> None:
    with (
        patch(
            "bin.bos_cli.doctor.handle_doctor",
            side_effect=RuntimeError("doctor warning"),
        ),
        patch(
            "subprocess.run",
            return_value=subprocess.CompletedProcess(
                args=["python3", "-m", "bin.bos_cli.main", "doctor"],
                returncode=0,
                stdout="fallback doctor\n",
            ),
        ),
    ):
        assert _step_run_doctor() is True

    assert "fallback doctor" in capsys.readouterr().out
