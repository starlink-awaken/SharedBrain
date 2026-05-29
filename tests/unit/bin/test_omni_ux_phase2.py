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
# Test Omni Ux Phase2 ≡ Test
# 内涵 ≝ {Test, Omni, Ux, Phase2}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestOmniUxPhase2)}
# 功能 ⊢ {Test_Omni, Omni_Ux, Ux_Init}
# =============================================================================

import json
from unittest.mock import MagicMock, patch

import pytest

from bin.bos_cli.api_client import DaemonConnectionError
from bin.bos_cli.task_cmd import handle_task_list, handle_task_status, handle_task_submit


class TestHybridUXTask:
    def test_task_list_json_offline(self, capsys):
        args = MagicMock(json=True, all=False)
        with patch("bin.bos_cli.task_cmd.bos_call", side_effect=DaemonConnectionError("offline")):
            handle_task_list(args)

        captured = capsys.readouterr()
        data = json.loads(captured.out)
        assert data == []  # Offline returns empty list for JSON

    def test_task_list_offline_shows_safe_next_step(self):
        args = MagicMock(json=False, all=False)

        infos: list[str] = []
        with (
            patch("bin.bos_cli.task_cmd.bos_call", side_effect=DaemonConnectionError("offline")),
            patch("bin.bos_cli.task_cmd.print_info", side_effect=infos.append),
        ):
            handle_task_list(args)

        assert infos == [
            "Daemon is offline, so remote task history is unavailable.",
            "Next: run bos daemon start, then retry bos task list.",
        ]

    def test_task_list_empty_state_points_to_submit(self):
        args = MagicMock(json=False, all=False)

        infos: list[str] = []
        with (
            patch("bin.bos_cli.task_cmd.bos_call", return_value={"status": "success", "data": []}),
            patch("bin.bos_cli.task_cmd.print_info", side_effect=infos.append),
        ):
            handle_task_list(args)

        assert infos == [
            "No tasks recorded yet.",
            'Next: run bos task submit --intent "..." --yes.',
        ]

    def test_task_status_json_success(self, capsys):
        args = MagicMock(json=True, task_id="VIS-123")
        mock_res = {
            "status": "success",
            "data": {"intent": "test", "phase": "plan", "progress": 50},
        }
        with patch("bin.bos_cli.task_cmd.bos_call", return_value=mock_res):
            handle_task_status(args)

        captured = capsys.readouterr()
        data = json.loads(captured.out)
        assert data["status"] == "success"
        assert data["data"]["progress"] == 50

    def test_task_status_json_success_unwraps_nested_success(self, capsys):
        args = MagicMock(json=True, task_id="VIS-456")
        mock_res = {
            "status": "success",
            "data": {
                "status": "success",
                "data": {"task_id": "VIS-456", "intent": "test", "phase": "plan", "progress": 25},
            },
        }
        with patch("bin.bos_cli.task_cmd.bos_call", return_value=mock_res):
            handle_task_status(args)

        captured = capsys.readouterr()
        data = json.loads(captured.out)
        assert data["status"] == "success"
        assert data["data"]["task_id"] == "VIS-456"
        assert data["data"]["progress"] == 25

    def test_task_status_completed_shows_results_follow_up(self):
        args = MagicMock(json=False, task_id="VIS-123")
        mock_res = {
            "status": "success",
            "data": {
                "task_id": "VIS-123",
                "intent": "test",
                "phase": "done",
                "assigned_worker": "worker-1",
                "progress": 100,
                "status": "COMPLETED",
            },
        }

        printed: list[str] = []
        with (
            patch("bin.bos_cli.task_cmd.bos_call", return_value=mock_res),
            patch("bin.bos_cli.task_cmd.console.print", side_effect=printed.append),
            patch("bin.bos_cli.task_cmd.console.rule"),
        ):
            handle_task_status(args)

        rendered = "\n".join(printed)
        assert "bos results show VIS-123" in rendered

    def test_task_submit_approval_required_hands_off_to_approval_journey(self, capsys):
        args = MagicMock(
            json=False,
            headless=False,
            file=None,
            intent="run a governed action",
            yes=True,
            param=[],
        )
        mock_res = {
            "status": "approval_required",
            "proposal_id": "proposal-task-1",
            "requested_by": "task:submit",
            "summary": "Approval required for governed task submission",
            "approval_type": "governance",
            "governance_scope": "cluster",
            "blast_radius": "cluster",
            "required_fields": ["approval_receipt"],
        }

        with (
            patch("bin.bos_cli.task_cmd.bos_call", return_value=mock_res),
            patch("rich.live.Live"),
            patch("rich.spinner.Spinner"),
            pytest.raises(SystemExit),
        ):
            handle_task_submit(args)

        output = capsys.readouterr().out
        assert "approval required" in output.lower()
        assert "proposal-task-1" in output
        assert "bos approval doctor" in output
        assert "bos approval pending --limit 10" in output
        assert "bos approval show <proposal_id>" in output

    def test_task_submit_stamps_flagship_journey_for_research_intent(self):
        args = MagicMock(
            json=False,
            headless=False,
            file=None,
            intent="Run research via Minerva and Sophia, then store truth in SSOT",
            yes=True,
            param=[],
        )
        captured_payloads: list[dict] = []

        def _fake_bos_call(_uri, payload):
            captured_payloads.append(payload)
            return {"status": "success", "data": {"task_id": "VIS-9000"}}

        with (
            patch("bin.bos_cli.task_cmd.bos_call", side_effect=_fake_bos_call),
            patch("bin.bos_cli.task_cmd.print_success"),
            patch("bin.bos_cli.task_cmd.print_info"),
            patch("rich.live.Live"),
            patch("rich.spinner.Spinner"),
        ):
            handle_task_submit(args)

        assert captured_payloads[0]["journey_id"] == "flagship_research"
        assert (
            captured_payloads[0]["journey_display_name"]
            == "Flagship research result-home journey"
        )

    def test_task_status_approval_required_hands_off_to_approval_journey(self, capsys):
        args = MagicMock(json=False, task_id="VIS-789")
        mock_res = {
            "status": "approval_required",
            "proposal_id": "proposal-task-2",
            "requested_by": "task:status",
            "summary": "Approval required before the task can continue",
            "approval_type": "governance",
            "governance_scope": "cluster",
            "blast_radius": "cluster",
            "required_fields": ["approval_receipt"],
        }

        with (
            patch("bin.bos_cli.task_cmd.bos_call", return_value=mock_res),
            pytest.raises(SystemExit),
        ):
            handle_task_status(args)

        output = capsys.readouterr().out
        assert "approval required" in output.lower()
        assert "proposal-task-2" in output
        assert "bos approval doctor" in output
        assert "bos approval show <proposal_id>" in output
        assert "bos approval pending --limit 10" in output

    def test_task_status_error_schema_did_you_mean(self, capsys):
        args = MagicMock(json=False, task_id="WRONG")
        mock_res = {"status": "error", "message": "Not found"}

        errors = []
        with (
            patch("bin.bos_cli.task_cmd.bos_call", return_value=mock_res),
            patch(
                "bin.bos_cli.task_cmd.print_error_payload",
                side_effect=lambda p, c=None: errors.append(p),
            ),
            pytest.raises(SystemExit),
        ):
            handle_task_status(args)

        assert len(errors) == 1
        assert "Run 'bos task list' to pick a valid task ID." in errors[0]["error"]["hint"]
