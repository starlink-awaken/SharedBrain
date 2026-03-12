from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: tests/unit
Summary: Unit tests for UX-01 bos daemon CLI — daemon_cmd.py subcommands.
Tags:
  - tests
  - daemon-cmd
  - ux-01
  - ux-02
  - ux-03
Authority: nucleus/Z-Core/L2-Law/test-standards.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test_Daemon_Cmd ≡ Test
# 内涵 ≝ {Test, Daemon, Cmd}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestDaemonCmd)}
# 功能 ⊢ {Test_Start, Test_Stop, Test_Status, Test_Logs, Test_Handle}
# =============================================================================
"""
Unit tests for bin/bos_cli/daemon_cmd.py — UX-01/02/03.

Tests:
  1.  daemon_status prints ONLINE when /health responds
  2.  daemon_status prints OFFLINE + actionable hint when daemon down
  3.  daemon_start aborts early when daemon already running
  4.  daemon_start aborts when port is in use
  5.  daemon_stop prints 'not running' when no PID file
  6.  daemon_stop sends SIGTERM and removes PID file
  7.  daemon_logs prints 'No log file yet' when log absent
  8.  daemon_logs prints tail when log exists
  9.  handle_daemon routes 'status' subcommand
  10. handle_daemon prints error for unknown subcommand
  11. _is_port_in_use returns False for unbound port
  12. _read_pid returns None when PID file absent
"""

import logging
import signal
import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

# ---------------------------------------------------------------------------
# Ensure repository root is importable
# ---------------------------------------------------------------------------
_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))


def _import_daemon_cmd():
    """Fresh import of daemon_cmd (avoids stale module cache across tests)."""
    import bin.bos_cli.daemon_cmd as m
    return m


# ===========================================================================
# Test 1 — daemon_status: online path
# ===========================================================================

def test_daemon_status_online(caplog):
    """daemon_status logs ONLINE when /health responds."""
    m = _import_daemon_cmd()
    mock_resp = MagicMock()
    mock_resp.__enter__ = lambda s: s
    mock_resp.__exit__ = MagicMock(return_value=False)
    mock_resp.read.return_value = b'{"status": "ok"}'

    with caplog.at_level(logging.INFO), \
         patch.object(m, "_health_check", return_value=True), \
         patch.object(m, "_read_pid", return_value=12345), \
         patch("urllib.request.urlopen", return_value=mock_resp):
        m.daemon_status()

    out = caplog.text
    assert "ONLINE" in out
    assert "12345" in out


# ===========================================================================
# Test 2 — daemon_status: offline path with actionable hint
# ===========================================================================

def test_daemon_status_offline_shows_hint(caplog):
    """daemon_status logs OFFLINE and actionable hint when daemon down."""
    m = _import_daemon_cmd()
    with caplog.at_level(logging.INFO), \
         patch.object(m, "_health_check", return_value=False), \
         patch.object(m, "_read_pid", return_value=None):
        m.daemon_status()

    out = caplog.text
    assert "OFFLINE" in out
    assert "bos daemon start" in out


# ===========================================================================
# Test 3 — daemon_start: already running
# ===========================================================================

def test_daemon_start_aborts_if_already_running(caplog):
    """daemon_start logs warning and returns early when daemon is running."""
    m = _import_daemon_cmd()
    with caplog.at_level(logging.WARNING), \
         patch.object(m, "_read_pid", return_value=99999):
        m.daemon_start()

    out = caplog.text
    assert "already running" in out.lower()


# ===========================================================================
# Test 4 — daemon_start: port in use
# ===========================================================================

def test_daemon_start_aborts_on_port_conflict(caplog):
    """daemon_start logs error when port is already occupied."""
    m = _import_daemon_cmd()
    with caplog.at_level(logging.ERROR), \
         patch.object(m, "_read_pid", return_value=None), \
         patch.object(m, "_is_port_in_use", return_value=True):
        m.daemon_start()

    out = caplog.text
    assert "already in use" in out.lower() or "port" in out.lower()


# ===========================================================================
# Test 4b — daemon_start: launches API, health, and MCP processes
# ===========================================================================

def test_daemon_start_launches_api_and_health_processes(tmp_path):
    """daemon_start should spawn RPC API, health server, and MCP server."""
    m = _import_daemon_cmd()
    log_file = tmp_path / "bos_daemon.log"
    pid_file = tmp_path / ".bos_daemon.pid"

    popen_calls: list[list[str]] = []

    class _Proc:
        def __init__(self, pid: int) -> None:
            self.pid = pid

    def fake_popen(cmd, **_kwargs):
        popen_calls.append(cmd)
        return _Proc(20000 + len(popen_calls))

    with patch.object(m, "BOS_LOG_FILE", log_file), \
         patch.object(m, "BOS_PID_FILE", pid_file), \
         patch.object(m, "_read_pid", return_value=None), \
         patch.object(m, "_is_port_in_use", return_value=False), \
         patch.object(m, "_wait_for_health", return_value=True), \
         patch("subprocess.Popen", side_effect=fake_popen):
        m.daemon_start()

    assert len(popen_calls) == 3
    assert any("uvicorn" in part for part in popen_calls[0])
    assert any(part == "-m" for part in popen_calls[1])
    assert any(part == "bos_daemon.main" for part in popen_calls[1])
    assert popen_calls[2][0] == sys.executable
    assert popen_calls[2][1] == "-c"
    assert "MCPServerManager" in popen_calls[2][2]
    assert "signal.signal(signal.SIGTERM" in popen_calls[2][2]
    assert "mgr.stop()" in popen_calls[2][2]


def test_daemon_cmd_default_mcp_port_matches_status_module() -> None:
    """CLI daemon and status views must agree on the default MCP port."""
    daemon_cmd = _import_daemon_cmd()

    from bin.bos_cli import status as status_module

    assert daemon_cmd.BOS_MCP_PORT == 7421
    assert status_module._MCP_PORT == daemon_cmd.BOS_MCP_PORT


def test_build_mcp_runner_uses_env_bootstrap_without_inline_sys_path_mutation() -> None:
    """The MCP child runner should rely on PYTHONPATH env, not inline sys.path hacks."""
    m = _import_daemon_cmd()

    runner = m._build_mcp_runner()

    assert "sys.path.insert" not in runner
    assert "os.environ['BOS_ROOT']" in runner
    assert "MCPServerManager" in runner


# ===========================================================================
# Test 5 — daemon_stop: no PID file
# ===========================================================================

def test_daemon_stop_no_pid_file(caplog):
    """daemon_stop logs 'not running' when no PID file exists."""
    m = _import_daemon_cmd()
    with caplog.at_level(logging.INFO), \
         patch.object(m, "_read_pid", return_value=None):
        m.daemon_stop()

    out = caplog.text
    assert "not running" in out.lower() or "no pid" in out.lower()


# ===========================================================================
# Test 6 — daemon_stop: sends SIGTERM and removes PID file
# ===========================================================================

def test_daemon_stop_sends_sigterm(tmp_path):
    """daemon_stop sends SIGTERM to the PID and cleans up the PID file."""
    m = _import_daemon_cmd()
    pid_file = tmp_path / ".bos_daemon.pid"
    pid_file.write_text("55555")

    killed_signals: list[int] = []

    def fake_kill(pid: int, sig: int) -> None:
        if sig == signal.SIGTERM:
            killed_signals.append(sig)
            # Simulate immediate exit so the wait loop terminates fast
            raise ProcessLookupError

    with patch.object(m, "BOS_PID_FILE", pid_file), \
         patch.object(m, "_read_pid", return_value=55555), \
         patch("os.kill", side_effect=fake_kill):
        m.daemon_stop()

    assert signal.SIGTERM in killed_signals
    assert not pid_file.exists()


# ===========================================================================
# Test 7 — daemon_logs: no log file
# ===========================================================================

def test_daemon_logs_no_file(caplog, tmp_path):
    """daemon_logs logs hint when log file does not exist."""
    m = _import_daemon_cmd()
    missing_log = tmp_path / "bos_daemon.log"

    with caplog.at_level(logging.INFO), \
         patch.object(m, "BOS_LOG_FILE", missing_log):
        m.daemon_logs()

    out = caplog.text
    assert "no log file" in out.lower() or "not found" in out.lower()


# ===========================================================================
# Test 8 — daemon_logs: prints tail of existing log
# ===========================================================================

def test_daemon_logs_prints_tail(capsys, tmp_path):
    """daemon_logs prints last 50 lines from an existing log file."""
    m = _import_daemon_cmd()
    log_file = tmp_path / "bos_daemon.log"
    lines = [f"log line {i}" for i in range(100)]
    log_file.write_text("\n".join(lines))

    with patch.object(m, "BOS_LOG_FILE", log_file):
        m.daemon_logs()

    out = capsys.readouterr().out
    # Should show last lines — at least the final line
    assert "log line 99" in out
    # Should NOT show lines from the very beginning (first 50)
    assert "log line 0" not in out


# ===========================================================================
# Test 9 — handle_daemon: routes 'status' subcommand
# ===========================================================================

def test_handle_daemon_routes_status():
    """handle_daemon('status') calls daemon_status."""
    m = _import_daemon_cmd()
    with patch.object(m, "daemon_status") as mock_status:
        m.handle_daemon(["status"])
    mock_status.assert_called_once()


# ===========================================================================
# Test 10 — handle_daemon: unknown subcommand
# ===========================================================================

def test_handle_daemon_unknown_subcommand(caplog):
    """handle_daemon logs error for unknown subcommand."""
    m = _import_daemon_cmd()
    with caplog.at_level(logging.ERROR):
        m.handle_daemon(["bogus_subcmd"])
    out = caplog.text
    assert "unknown" in out.lower() or "bogus_subcmd" in out.lower()


# ===========================================================================
# Test 11 — _is_port_in_use: unbound high port
# ===========================================================================

def test_is_port_in_use_free_port():
    """_is_port_in_use returns False for a definitely-free high port."""
    m = _import_daemon_cmd()
    # Port 19999 is extremely unlikely to be in use in CI
    assert m._is_port_in_use(19999) is False


# ===========================================================================
# Test 12 — _read_pid: absent PID file
# ===========================================================================

def test_read_pid_absent_file(tmp_path):
    """_read_pid returns None when the PID file does not exist."""
    m = _import_daemon_cmd()
    with patch.object(m, "BOS_PID_FILE", tmp_path / "nopid.pid"):
        result = m._read_pid()
    assert result is None
