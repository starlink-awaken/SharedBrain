import json
from argparse import Namespace
from unittest.mock import MagicMock, patch

import bin.bos_cli.init_cmd as init_mod
from bin.bos_cli.daemon_cmd import daemon_status, daemon_stop
from bin.bos_cli.init_cmd import handle_init


class TestHybridUXDaemon:
    def test_daemon_status_json_offline(self, capsys):
        args = MagicMock(json=True)
        with (
            patch("bin.bos_cli.daemon_cmd._read_pid", return_value=None),
            patch("bin.bos_cli.daemon_cmd._health_check", return_value=False),
        ):
            daemon_status(args)

        captured = capsys.readouterr()
        data = json.loads(captured.out)
        assert data["online"] is False
        assert data["pid"] is None
        assert "port" in data

    def test_daemon_stop_json_already_stopped(self, capsys):
        args = MagicMock(json=True)
        with patch("bin.bos_cli.daemon_cmd._read_pid", return_value=None):
            daemon_stop(args)

        captured = capsys.readouterr()
        data = json.loads(captured.out)
        assert data["status"] == "success"
        assert "not running" in data["message"]


class TestHybridUXInit:
    def test_init_json_already_initialized(self, tmp_path, monkeypatch, capsys):
        args = Namespace(
            json=True,
            wizard=False,
            auto=False,
            cluster=False,
            verbose=False,
            bootstrap=[],
        )
        monkeypatch.setattr(init_mod, "PROJECT_ROOT", tmp_path)
        marker = tmp_path / "config" / ".bos_initialized"
        monkeypatch.setattr(init_mod, "MARKER_FILE", marker)
        marker.parent.mkdir(parents=True, exist_ok=True)
        marker.write_text('{"initialized_at": "test-time"}')

        handle_init(args)

        captured = capsys.readouterr()
        data = json.loads(captured.out)
        assert data["status"] == "success"
        assert data["message"] == "Already initialized."
        assert data["initialized_at"] == "test-time"
