"""
---
Type: Test
Status: ACTIVE
Version: 0.1.0
Owner: '@Copilot'
Layer: Z-Microkernel
Summary: Focused Wave 13 coverage for UnifiedControlPlane exception governance.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""

from __future__ import annotations

from typing import Any

import pytest

from nucleus.Z_Microkernel.organs.unified_control_plane import UnifiedControlPlane


class ExternalMonitoringTimeout(TimeoutError):
    """Custom monitoring failure that should propagate."""


class ExternalGovernanceRuntimeError(RuntimeError):
    """Custom governance failure that should propagate."""


class ExternalCleanupOSError(OSError):
    """Custom cleanup failure that should propagate."""


class ExternalVerificationValueError(ValueError):
    """Custom verification failure that should propagate."""


def _step_by_name(result: dict[str, Any], name: str) -> dict[str, Any]:
    return next(step for step in result["steps"] if step["name"] == name)


def _step_statuses(result: dict[str, Any]) -> dict[str, str]:
    return {step["name"]: step["status"] for step in result["steps"]}


def test_coordinate_cleanup_and_monitoring_success_logs_event() -> None:
    plane = UnifiedControlPlane()

    result = plane.coordinate_cleanup_and_monitoring("memory")

    assert result["domain"] == "memory"
    assert result["dry_run"] is True
    assert _step_statuses(result) == {
        "monitoring_assessment": "completed",
        "governance_decision": "completed",
        "cleanup_execution": "dry_run",
        "effect_verification": "completed",
    }
    assert _step_by_name(result, "monitoring_assessment")["risk_level"] == "low"
    assert _step_by_name(result, "governance_decision")["decision"] == "approve_cleanup"
    assert _step_by_name(result, "cleanup_execution")["items_cleaned"] == 100
    assert _step_by_name(result, "effect_verification")["storage_reduction_mb"] == 500

    [event] = plane.get_recent_events(limit=1)
    assert event.event_type == "cleanup_coordination"
    assert event.source == "control_plane"
    assert event.target == "memory"
    assert event.payload == result


def test_coordinate_cleanup_supported_monitoring_failure_keeps_later_steps_pending(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    plane = UnifiedControlPlane()

    def fail_monitoring(self: UnifiedControlPlane, *_args: Any, **_kwargs: Any) -> dict[str, Any]:
        raise TimeoutError("monitoring unavailable")

    monkeypatch.setattr(
        UnifiedControlPlane,
        "_run_monitoring_assessment",
        fail_monitoring,
        raising=False,
    )

    result = plane.coordinate_cleanup_and_monitoring("memory")

    assert _step_statuses(result) == {
        "monitoring_assessment": "failed",
        "governance_decision": "pending",
        "cleanup_execution": "pending",
        "effect_verification": "pending",
    }
    assert _step_by_name(result, "monitoring_assessment")["error"] == "monitoring unavailable"
    assert plane.get_recent_events(limit=1)[0].payload == result


@pytest.mark.parametrize(
    ("helper_name", "step_name", "failure", "expected_statuses"),
    [
        (
            "_run_governance_decision",
            "governance_decision",
            RuntimeError("governance unavailable"),
            {
                "monitoring_assessment": "completed",
                "governance_decision": "failed",
                "cleanup_execution": "pending",
                "effect_verification": "pending",
            },
        ),
        (
            "_run_cleanup_execution",
            "cleanup_execution",
            OSError("cleanup unavailable"),
            {
                "monitoring_assessment": "completed",
                "governance_decision": "completed",
                "cleanup_execution": "failed",
                "effect_verification": "pending",
            },
        ),
        (
            "_run_effect_verification",
            "effect_verification",
            ValueError("verification unavailable"),
            {
                "monitoring_assessment": "completed",
                "governance_decision": "completed",
                "cleanup_execution": "dry_run",
                "effect_verification": "failed",
            },
        ),
    ],
)
def test_coordinate_cleanup_supported_later_step_failures_degrade(
    monkeypatch: pytest.MonkeyPatch,
    helper_name: str,
    step_name: str,
    failure: BaseException,
    expected_statuses: dict[str, str],
) -> None:
    plane = UnifiedControlPlane()

    def fail_step(self: UnifiedControlPlane, *_args: Any, **_kwargs: Any) -> dict[str, Any]:
        raise failure

    monkeypatch.setattr(UnifiedControlPlane, helper_name, fail_step, raising=False)

    result = plane.coordinate_cleanup_and_monitoring("memory")

    assert _step_statuses(result) == expected_statuses
    assert _step_by_name(result, step_name)["error"] == str(failure)
    assert plane.get_recent_events(limit=1)[0].payload == result


@pytest.mark.parametrize(
    ("helper_name", "failure_type"),
    [
        ("_run_monitoring_assessment", ExternalMonitoringTimeout),
        ("_run_governance_decision", ExternalGovernanceRuntimeError),
        ("_run_cleanup_execution", ExternalCleanupOSError),
        ("_run_effect_verification", ExternalVerificationValueError),
    ],
)
def test_coordinate_cleanup_unsupported_custom_step_failures_propagate(
    monkeypatch: pytest.MonkeyPatch,
    helper_name: str,
    failure_type: type[BaseException],
) -> None:
    plane = UnifiedControlPlane()

    def fail_step(self: UnifiedControlPlane, *_args: Any, **_kwargs: Any) -> dict[str, Any]:
        raise failure_type("custom failure")

    monkeypatch.setattr(UnifiedControlPlane, helper_name, fail_step, raising=False)

    with pytest.raises(failure_type, match="custom failure"):
        plane.coordinate_cleanup_and_monitoring("memory")
