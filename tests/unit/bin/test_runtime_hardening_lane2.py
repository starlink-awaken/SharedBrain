from __future__ import annotations

import json
from argparse import Namespace

from rich.panel import Panel

from bin.bos_cli import daemon_cmd
from bin.bos_cli.pulse import get_metrics_panel, get_pulse_table


def test_daemon_start_honors_port_override(monkeypatch, tmp_path, capsys) -> None:
    popen_calls: list[list[str]] = []
    wait_probe: dict[str, object] = {}
    pid_counter = {"value": 1100}

    class _FakeProc:
        def __init__(self, pid: int) -> None:
            self.pid = pid

    def _fake_popen(cmd, **kwargs):
        popen_calls.append(cmd)
        pid_counter["value"] += 1
        assert kwargs["env"]["BOS_API_PORT"] == "9555"
        return _FakeProc(pid_counter["value"])

    def _fake_wait(*, api_port=None, max_wait_s=15, interval_s=0.5):  # noqa: ARG001
        wait_probe["api_port"] = api_port
        return True

    monkeypatch.setattr(daemon_cmd, "_read_pid", lambda: None)
    monkeypatch.setattr(daemon_cmd, "_is_port_in_use", lambda _port: False)
    monkeypatch.setattr(daemon_cmd, "_wait_for_health", _fake_wait)
    monkeypatch.setattr(daemon_cmd.subprocess, "Popen", _fake_popen)
    monkeypatch.setattr(daemon_cmd, "BOS_PID_FILE", tmp_path / ".bos_daemon.pid")
    monkeypatch.setattr(daemon_cmd, "BOS_LOG_FILE", tmp_path / "logs" / "bos_daemon.log")

    daemon_cmd.daemon_start(Namespace(json=True, port=9555, log_level="info"))
    payload = json.loads(capsys.readouterr().out)

    assert payload["status"] == "success"
    assert payload["api_port"] == 9555
    assert wait_probe["api_port"] == 9555
    assert any(
        len(cmd) >= 4
        and cmd[1:4] == ["-m", "uvicorn", "bos_daemon.api:app"]
        and "--port" in cmd
        and cmd[cmd.index("--port") + 1] == "9555"
        for cmd in popen_calls
    )


def test_get_pulse_table_handles_invalid_logs_payload(monkeypatch) -> None:
    monkeypatch.setattr(
        "bin.bos_cli.pulse.bos_call",
        lambda *_args, **_kwargs: {"status": "success", "logs": {"bad": "payload"}},
    )

    panel, node_counter = get_pulse_table(limit=5)

    assert isinstance(panel, Panel)
    assert "invalid logs payload" in str(panel.renderable)
    assert node_counter == {}


def test_get_metrics_panel_includes_control_plane_evidence(monkeypatch) -> None:
    monkeypatch.setattr(
        "bin.bos_cli.pulse.bos_call",
        lambda *_args, **_kwargs: {
            "metrics": {
                "eu": {"balance": 10.0, "spent_total": 4.0},
                "health": {"status": "healthy"},
                "uptime_seconds": 42.0,
                "control_plane": {
                    "gate": {"block_rate": 0.25},
                    "approval": {"submissions_total": 2},
                    "continuity": {"dispatch_succeeded_total": 1},
                    "dispatch": {"total": 8},
                },
            }
        },
    )

    panel = get_metrics_panel()

    assert isinstance(panel, Panel)
    renderable = str(panel.renderable)
    assert "Control Plane Evidence" in renderable
    assert "Gate Block Rate" in renderable
    assert "Approval Submissions" in renderable
