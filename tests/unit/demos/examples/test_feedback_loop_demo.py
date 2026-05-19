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
# Test Feedback Loop Demo ≡ Test
# 内涵 ≝ {Test, Feedback, Loop, Demo}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestFeedbackLoopDemo)}
# 功能 ⊢ {Test_Feedback, Feedback_Loop, Loop_Init}
# =============================================================================

# ---
# domain: global
# layer: test
# status: active
# ---

import json
from types import SimpleNamespace
from unittest.mock import patch

import requests

from demos.examples.demos import feedback_loop_demo as demo


class _Response:
    def __init__(self, *, json_data=None, text: str = "", status_error: Exception | None = None):
        self._json_data = json_data
        self.text = text
        self._status_error = status_error

    def json(self):
        return self._json_data

    def raise_for_status(self) -> None:
        if self._status_error is not None:
            raise self._status_error


class TestCheckDaemon:
    def test_returns_false_on_request_failure(self):
        with patch.object(demo.requests, "get", side_effect=requests.Timeout("unreachable")):
            assert demo._check_daemon() is False


class TestReadMetrics:
    def test_returns_empty_dict_on_invalid_metric_value(self):
        response = _Response(text="bos_eu_balance not-a-number")

        with patch.object(demo.requests, "get", return_value=response):
            assert demo._read_metrics() == {}


class TestSubmitAndWait:
    def test_ignores_poll_errors_before_success(self):
        post_response = _Response(json_data={"task_id": "task-1"})
        poll_success = _Response(json_data={"status": "COMPLETED", "id": "task-1"})

        with (
            patch.object(demo.requests, "post", return_value=post_response),
            patch.object(
                demo.requests,
                "get",
                side_effect=[requests.Timeout("poll timeout"), poll_success],
            ),
            patch.object(demo.time, "sleep", return_value=None),
        ):
            result = demo._submit_and_wait("demo intent", timeout=0.5)

        assert result["status"] == "COMPLETED"
        assert result["id"] == "task-1"

    def test_returns_error_when_submit_request_fails(self):
        with patch.object(
            demo.requests, "post", side_effect=requests.RequestException("submit failed")
        ):
            result = demo._submit_and_wait("demo intent", timeout=0.5)

        assert result["status"] == "ERROR"
        assert "submit failed" in result["error"]


class TestEvolutionMetrics:
    def test_returns_failure_message_when_loader_exec_fails(self, tmp_path):
        project_root = tmp_path
        evo_path = project_root / "organs" / "D_Governance" / "organs"
        evo_path.mkdir(parents=True)
        (evo_path / "evolution_metrics.py").write_text("class EvolutionMetrics: ...\n")

        class _Loader:
            def exec_module(self, module):
                raise RuntimeError("boom")

        spec = SimpleNamespace(loader=_Loader())

        with (
            patch.object(demo, "PROJECT_ROOT", project_root),
            patch("importlib.util.spec_from_file_location", return_value=spec),
            patch("importlib.util.module_from_spec", return_value=object()),
        ):
            summary = demo._try_evolution_metrics()

        assert summary == "(evolution_metrics load failed: boom)"


class TestWeeklySummaryHint:
    def test_recovers_from_invalid_existing_json(self, tmp_path):
        metrics_db = tmp_path / "data" / "db" / "core"
        weekly_summary = metrics_db / "weekly_summary.json"
        metrics_db.mkdir(parents=True)
        weekly_summary.write_text("{invalid json")

        before = {"eu_spent_total": 10.0}
        after = {"eu_spent_total": 12.5}
        task_result = {"status": "COMPLETED"}

        with (
            patch.object(demo, "METRICS_DB", metrics_db),
            patch.object(demo, "WEEKLY_SUMMARY", weekly_summary),
        ):
            demo._update_weekly_summary_hint(before, after, task_result)

        summary = json.loads(weekly_summary.read_text())
        assert summary["tasks"]["submitted"] == 1
        assert summary["tasks"]["done"] == 1
        assert summary["eu"]["consumed"] == 2.5


class TestMain:
    def test_returns_zero_when_weekly_summary_update_fails(self):
        before = {
            "bos_eu_balance": 100.0,
            "bos_eu_spent_total": 10.0,
            "bos_tasks_total": 1.0,
            "bos_workers_active": 1.0,
            "bos_wow_event_total": 0.0,
            "bos_daemon_uptime_seconds": 1.0,
        }
        after = {
            "bos_eu_balance": 99.0,
            "bos_eu_spent_total": 11.0,
            "bos_tasks_total": 2.0,
            "bos_workers_active": 1.0,
            "bos_wow_event_total": 1.0,
            "bos_daemon_uptime_seconds": 2.0,
        }

        with (
            patch.object(demo, "_check_daemon", return_value=True),
            patch.object(demo, "_read_metrics", side_effect=[before, after]),
            patch.object(
                demo, "_submit_and_wait", return_value={"status": "COMPLETED", "id": "task-1"}
            ),
            patch.object(demo, "_try_evolution_metrics", return_value=None),
            patch.object(demo, "_update_weekly_summary_hint", side_effect=OSError("disk full")),
        ):
            assert demo.main() == 0
