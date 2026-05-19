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
# Test Activation Demo ≡ Test
# 内涵 ≝ {Test, Activation, Demo}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestActivationDemo)}
# 功能 ⊢ {Test_Activation, Activation_Demo, Demo_Init}
# =============================================================================

# ---
# domain: global
# layer: test
# status: active
# ---

import json
from unittest.mock import patch

import pytest
import requests

from demos.examples.demos import activation_demo as demo


class UnsupportedError(RuntimeError):
    """Custom exception that demo boundaries must not swallow."""


class _Response:
    def __init__(
        self,
        *,
        json_data: object | None = None,
        json_error: Exception | None = None,
        text: str = "",
    ) -> None:
        self._json_data = json_data
        self._json_error = json_error
        self.text = text

    def json(self) -> object:
        if self._json_error is not None:
            raise self._json_error
        return self._json_data


class TestCheckDaemon:
    def test_returns_false_on_request_failure(self) -> None:
        with patch.object(demo.requests, "get", side_effect=requests.Timeout("unreachable")):
            assert demo.check_daemon() is False

    def test_returns_false_on_parse_failure(self) -> None:
        response = _Response(json_error=json.JSONDecodeError("bad json", "{}", 0))

        with patch.object(demo.requests, "get", return_value=response):
            assert demo.check_daemon() is False

    def test_does_not_swallow_unsupported_exception(self) -> None:
        with patch.object(demo.requests, "get", side_effect=UnsupportedError("boom")):
            with pytest.raises(UnsupportedError, match="boom"):
                demo.check_daemon()


class TestReadMetrics:
    def test_returns_empty_dict_on_request_failure(self) -> None:
        with patch.object(demo.requests, "get", side_effect=requests.Timeout("unreachable")):
            assert demo.read_metrics() == {}

    def test_returns_empty_dict_on_invalid_metric_value(self) -> None:
        response = _Response(text="bos_eu_balance not-a-number")

        with patch.object(demo.requests, "get", return_value=response):
            assert demo.read_metrics() == {}

    def test_does_not_swallow_unsupported_exception(self) -> None:
        with patch.object(demo.requests, "get", side_effect=UnsupportedError("boom")):
            with pytest.raises(UnsupportedError, match="boom"):
                demo.read_metrics()


class TestPollTask:
    def test_ignores_supported_failures_before_later_success(self) -> None:
        with (
            patch.object(
                demo,
                "_get",
                side_effect=[
                    requests.Timeout("poll timeout"),
                    ValueError("bad payload"),
                    {"status": "DONE", "task_id": "task-1"},
                ],
            ),
            patch.object(demo.time, "sleep", return_value=None),
        ):
            result = demo.poll_task("task-1", timeout=0.5)

        assert result["status"] == "DONE"
        assert result["task_id"] == "task-1"

    def test_returns_timeout_after_supported_failures(self) -> None:
        with (
            patch.object(demo, "_get", side_effect=requests.Timeout("poll timeout")),
            patch.object(demo.time, "sleep", return_value=None),
            patch.object(demo.time, "time", side_effect=[0.0, 0.0, 0.6]),
        ):
            result = demo.poll_task("task-1", timeout=0.5)

        assert result == {"status": "TIMEOUT", "task_id": "task-1"}

    def test_does_not_swallow_unsupported_exception(self) -> None:
        with (
            patch.object(demo, "_get", side_effect=UnsupportedError("boom")),
            patch.object(demo.time, "sleep", return_value=None),
        ):
            with pytest.raises(UnsupportedError, match="boom"):
                demo.poll_task("task-1", timeout=0.5)


class TestMain:
    def test_degrades_gracefully_for_expected_submission_and_health_failures(
        self,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        metrics_before = {"bos_eu_balance": 100.0, "bos_eu_spent_total": 10.0}
        metrics_after = {"bos_eu_balance": 100.0, "bos_eu_spent_total": 10.0}

        with (
            patch.object(demo, "check_daemon", return_value=True),
            patch.object(demo, "read_metrics", side_effect=[metrics_before, metrics_after]),
            patch.object(demo, "submit_task", side_effect=requests.RequestException("api offline")),
            patch.object(demo.requests, "get", side_effect=requests.Timeout("health unavailable")),
        ):
            assert demo.main() == 0

        output = capsys.readouterr().out
        assert "Task submission failed: api offline" in output
        assert "health endpoint not available: health unavailable" in output

    def test_does_not_swallow_unexpected_submission_exception(self) -> None:
        metrics_before = {"bos_eu_balance": 100.0, "bos_eu_spent_total": 10.0}
        metrics_after = {"bos_eu_balance": 100.0, "bos_eu_spent_total": 10.0}

        with (
            patch.object(demo, "check_daemon", return_value=True),
            patch.object(demo, "read_metrics", side_effect=[metrics_before, metrics_after]),
            patch.object(demo, "submit_task", side_effect=UnsupportedError("boom")),
        ):
            with pytest.raises(UnsupportedError, match="boom"):
                demo.main()
