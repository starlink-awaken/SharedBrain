import json
import pytest
from unittest.mock import patch, MagicMock

from bin.bos_cli.daemon_cmd import daemon_status, daemon_start, daemon_stop
from bin.bos_cli.init_cmd import handle_init

class TestHybridUXDaemon:
    def test_daemon_status_json_offline(self, capsys):
        args = MagicMock(json=True)
        with patch("bin.bos_cli.daemon_cmd._read_pid", return_value=None), \
             patch("bin.bos_cli.daemon_cmd._health_check", return_value=False):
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
    def test_init_json_already_initialized(self, capsys):
        args = MagicMock(json=True)
        
        # Mocking Path methods to simulate already initialized
        with patch("pathlib.Path.exists", return_value=True), \
             patch("pathlib.Path.read_text", return_value='{"initialized_at": "test-time"}'):
            handle_init(args)
            
        captured = capsys.readouterr()
        data = json.loads(captured.out)
        assert data["status"] == "success"
        assert data["message"] == "Already initialized."
        assert data["initialized_at"] == "test-time"
