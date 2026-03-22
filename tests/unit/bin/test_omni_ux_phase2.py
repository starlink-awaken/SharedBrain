import json
from unittest.mock import MagicMock, patch

import pytest

from bin.bos_cli.api_client import DaemonConnectionError
from bin.bos_cli.task_cmd import handle_task_list, handle_task_status


class TestHybridUXTask:
    def test_task_list_json_offline(self, capsys):
        args = MagicMock(json=True, all=False)
        with patch("bin.bos_cli.task_cmd.bos_call", side_effect=DaemonConnectionError("offline")):
            handle_task_list(args)

        captured = capsys.readouterr()
        data = json.loads(captured.out)
        assert data == []  # Offline returns empty list for JSON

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
        assert "Did you mean to run 'bos task list'?" in errors[0]["error"]["hint"]
