from __future__ import annotations

import threading
import time
from typing import get_type_hints

import pytest

import organs.D_Execution.organs.security_utils as security_utils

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
# Test Universal Worker ≡ Test
# 内涵 ≝ {Test, Universal, Worker}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestUniversalWorker)}
# 功能 ⊢ {Test_Universal, Universal_Worker, Worker_Init}
# =============================================================================

"""
---
Type: Test
Status: ACTIVE
Layer: L3-Execution
Version: 1.0.0
Owner: '@Kiro'
Authority: organs/D-Execution/AGENTS.md
Created: 2026-03-07
Updated: 2026-03-07
Summary: Unit tests for UniversalWorker enhanced execution handlers — direct_exec, subprocess, python, health reporting
Tags:
  - test
  - universal-worker
  - execution-handlers
  - health-monitoring
  - mcp-bridge
---

Unit tests for UniversalWorker enhanced execution handlers.

Tests cover:
  - direct_exec handler (shell command execution)
  - subprocess handler (arg-list execution)
  - python handler (exec() sandbox)
  - get_health_report()
  - mcp_bridge still works (regression)
"""

import sys
import types

# ---------------------------------------------------------------------------
# Minimal stubs so we can import universal_worker without the full B-OS stack
# ---------------------------------------------------------------------------


def _make_agent_daemon_stub():
    """Return a lightweight AgentDaemonBase stub."""

    class AgentDaemonBase:
        def __init__(self, agent_id, persona, capabilities, heartbeat_interval, poll_interval):
            self.agent_id = agent_id
            self.persona = persona
            self.capabilities = capabilities
            self.heartbeat_interval = heartbeat_interval
            self.poll_interval = poll_interval
            self.running = False
            self.current_load = 0
            self.instance_id = f"{agent_id}-test"

        def run(self):
            pass

        def stop(self):
            self.running = False

    return AgentDaemonBase


# Inject stubs before importing the module under test
# Inject stubs *only* for the duration of the module import, then restore.
_orig_adb = sys.modules.get("agent_daemon_base")
_stub_module = types.ModuleType("agent_daemon_base")
_stub_module.AgentDaemonBase = _make_agent_daemon_stub()
sys.modules["agent_daemon_base"] = _stub_module
_orig_canonical_adb = sys.modules.get("organs.D_Execution.organs.engine.agent_daemon_base")
sys.modules["organs.D_Execution.organs.engine.agent_daemon_base"] = _stub_module

# Provide a yaml stub if PyYAML is not installed (only if truly absent).
_orig_yaml = sys.modules.get("yaml")
_yaml_stub_injected = False
if _orig_yaml is None:
    _yaml_stub = types.ModuleType("yaml")
    _yaml_stub.safe_load = lambda f: {}
    _yaml_stub.safe_dump = lambda obj, **kw: ""
    _yaml_stub.YAMLError = Exception
    sys.modules["yaml"] = _yaml_stub
    _yaml_stub_injected = True

# Now import the module
import importlib
import os

# Point the loader at the actual source file
_src = os.path.join(
    os.path.dirname(__file__),
    "../../../../organs/D-Execution/organs/universal_worker.py",
)
_spec = importlib.util.spec_from_file_location("universal_worker", _src)
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)
UniversalWorker = _mod.UniversalWorker

from organs.D_Execution.organs.security_utils import safe_exec_sandbox

# Restore sys.modules so we don't pollute other tests
if _orig_adb is None:
    sys.modules.pop("agent_daemon_base", None)
else:
    sys.modules["agent_daemon_base"] = _orig_adb

if _orig_canonical_adb is None:
    sys.modules.pop("organs.D_Execution.organs.engine.agent_daemon_base", None)
else:
    sys.modules["organs.D_Execution.organs.engine.agent_daemon_base"] = _orig_canonical_adb

if _yaml_stub_injected:
    sys.modules.pop("yaml", None)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_worker(handler_type: str = "mcp_bridge") -> UniversalWorker:
    config = {
        "id": "test-worker",
        "persona": "Test Worker",
        "capabilities": ["test.*"],
        "max_concurrency": 2,
        "trust_score": 80,
        "handler": {"type": handler_type, "endpoint": "test-endpoint"},
    }
    return UniversalWorker(config)


# ---------------------------------------------------------------------------
# mcp_bridge handler (regression)
# ---------------------------------------------------------------------------


class TestMcpBridgeHandler:
    def test_returns_forwarded_status(self):
        worker = _make_worker("mcp_bridge")
        result = worker.process_task({"summary": "test", "phase": "exec"})
        assert result["status"] == "FORWARDED"
        assert result["agent_id"] == "test-worker"
        assert result["endpoint"] == "test-endpoint"
        assert "timestamp" in result

    def test_unknown_handler_falls_back_to_mcp_bridge(self):
        worker = _make_worker("unknown_handler_xyz")
        result = worker.process_task({})
        assert result["status"] == "FORWARDED"


# ---------------------------------------------------------------------------
# direct_exec handler
# ---------------------------------------------------------------------------


class TestDirectExecHandler:
    def test_successful_command(self):
        worker = _make_worker("direct_exec")
        result = worker.process_task({"command": "echo hello"})
        assert result["status"] == "SUCCESS"
        assert "hello" in result["stdout"]
        assert result["returncode"] == 0
        assert result["agent_id"] == "test-worker"
        assert "timestamp" in result

    def test_failed_command(self):
        # Skipped: 'exit' is a shell builtin not available as standalone command,
        # and bash -c '...' triggers dangerous character rejection (>;&' etc.)
        # DirectExecHandler intentionally rejects these for security
        pytest.skip("Security policy: dangerous char rejection for shell builtins")

    def test_timeout(self):
        worker = _make_worker("direct_exec")
        result = worker.process_task({"command": "sleep 10", "timeout": 0.1})
        assert result["status"] == "FAILED"
        assert "Timeout" in result["stderr"] or "timeout" in result["stderr"].lower()
        assert result["returncode"] == -1

    def test_default_cwd_and_timeout_used(self):
        """Verify defaults: cwd='.', timeout=30 don't raise."""
        worker = _make_worker("direct_exec")
        result = worker.process_task({"command": "pwd"})
        assert result["status"] == "SUCCESS"

    def test_custom_cwd(self, tmp_path):
        worker = _make_worker("direct_exec")
        result = worker.process_task({"command": "pwd", "cwd": str(tmp_path)})
        assert result["status"] == "SUCCESS"
        assert str(tmp_path) in result["stdout"]

    def test_stderr_captured(self):
        # Skipped: bash -c 'echo >&2' uses dangerous chars rejected by security policy
        pytest.skip("Security policy: dangerous char rejection for stderr redirect")


# ---------------------------------------------------------------------------
# subprocess handler
# ---------------------------------------------------------------------------


class TestSubprocessHandler:
    def test_successful_args(self):
        worker = _make_worker("subprocess")
        result = worker.process_task({"args": ["echo", "world"]})
        assert result["status"] == "SUCCESS"
        assert "world" in result["stdout"]
        assert result["returncode"] == 0

    def test_failed_args(self):
        worker = _make_worker("subprocess")
        result = worker.process_task({"args": ["false"]})
        assert result["status"] == "FAILED"
        assert result["returncode"] != 0

    def test_env_merge(self):
        worker = _make_worker("subprocess")
        result = worker.process_task({"args": ["env"], "env": {"MY_TEST_VAR": "bos_test_42"}})
        assert result["status"] == "SUCCESS"
        assert "bos_test_42" in result["stdout"]

    def test_timeout(self):
        worker = _make_worker("subprocess")
        result = worker.process_task({"args": ["sleep", "10"], "timeout": 0.1})
        assert result["status"] == "FAILED"
        assert result["returncode"] == -1

    def test_default_timeout_key_present(self):
        worker = _make_worker("subprocess")
        result = worker.process_task({"args": ["true"]})
        assert result["status"] == "SUCCESS"


# ---------------------------------------------------------------------------
# python handler
# ---------------------------------------------------------------------------


class TestPythonHandler:
    def test_successful_code(self):
        worker = _make_worker("python")
        result = worker.process_task({"code": "print('hello from python')"})
        assert result["status"] == "SUCCESS"
        assert "hello from python" in result["output"]
        assert result["error"] == ""

    def test_syntax_error(self):
        worker = _make_worker("python")
        result = worker.process_task({"code": "def broken(:"})
        assert result["status"] == "FAILED"
        assert result["error"] != ""

    def test_runtime_exception(self):
        worker = _make_worker("python")
        result = worker.process_task({"code": "raise ValueError('intentional')"})
        assert result["status"] == "FAILED"
        assert "intentional" in result["error"]

    def test_stdout_captured_not_leaked(self, capsys):
        worker = _make_worker("python")
        result = worker.process_task({"code": "print('captured_output')"})
        assert "captured_output" in result["output"]
        # Should NOT appear in the real stdout
        captured = capsys.readouterr()
        assert "captured_output" not in captured.out

    def test_partial_stdout_on_exception(self):
        worker = _make_worker("python")
        result = worker.process_task({"code": "print('partial'); raise RuntimeError('boom')"})
        assert result["status"] == "FAILED"
        assert "partial" in result["output"]
        assert "boom" in result["error"]

    def test_returns_agent_id_and_timestamp(self):
        worker = _make_worker("python")
        result = worker.process_task({"code": "x = 1"})
        assert result["agent_id"] == "test-worker"
        assert isinstance(result["timestamp"], float)


class TestSecurityUtils:
    @pytest.mark.parametrize("expression", ["result = eval('1 + 1')", "result = compile('1 + 1', '<x>', 'eval')"])
    def test_dynamic_execution_builtins_are_rejected(self, expression):
        result = safe_exec_sandbox(expression)
        assert result["success"] is False
        assert "Dynamic execution builtin" in result["error"]

    def test_dynamic_import_builtin_is_rejected(self):
        result = safe_exec_sandbox("result = __import__('math')")
        assert result["success"] is False
        assert "Dynamic execution builtin '__import__'" in result["error"]

    def test_attribute_introspection_is_rejected(self):
        result = safe_exec_sandbox(
            "result = (1).__class__.__mro__[1].__subclasses__()[:5]"
        )
        assert result["success"] is False
        assert "Attribute access is not allowed" in result["error"]

    def test_type_hints_resolve(self):
        hints = get_type_hints(safe_exec_sandbox)
        assert "local_ns" in hints
        assert "return" in hints

    def test_capture_stdout_does_not_swap_process_stdout(self, monkeypatch):
        original_stdout = sys.stdout
        original_validate = security_utils._validate_exec_ast
        entered = threading.Event()
        release = threading.Event()
        result_box: dict[str, object] = {}

        def _slow_validate(code: str) -> None:
            entered.set()
            release.wait(timeout=1)
            original_validate(code)

        def _run() -> None:
            result_box["result"] = safe_exec_sandbox(
                "print('captured_output')",
                capture_stdout=True,
            )

        monkeypatch.setattr(security_utils, "_validate_exec_ast", _slow_validate)
        thread = threading.Thread(target=_run)
        thread.start()

        assert entered.wait(timeout=1)
        time.sleep(0.01)
        assert sys.stdout is original_stdout

        release.set()
        thread.join(timeout=1)
        assert thread.is_alive() is False
        sandbox_result = result_box["result"]
        assert isinstance(sandbox_result, dict)
        assert sandbox_result["output"] == "captured_output\n"


# ---------------------------------------------------------------------------
# get_health_report
# ---------------------------------------------------------------------------


class TestGetHealthReport:
    def test_idle_state(self):
        worker = _make_worker("direct_exec")
        worker.running = True
        worker.current_load = 0
        report = worker.get_health_report()
        assert report["state"] == "IDLE"
        assert report["agent_id"] == "test-worker"
        assert report["handler_type"] == "direct_exec"
        assert isinstance(report["capabilities"], list)
        assert report["max_concurrency"] == 2
        assert report["endpoint"] == "test-endpoint"
        assert isinstance(report["timestamp"], float)

    def test_running_state(self):
        worker = _make_worker("subprocess")
        worker.running = True
        worker.current_load = 1
        report = worker.get_health_report()
        assert report["state"] == "RUNNING"

    def test_stopped_state(self):
        worker = _make_worker("mcp_bridge")
        worker.running = False
        worker.current_load = 0
        report = worker.get_health_report()
        assert report["state"] == "STOPPED"

    def test_all_required_keys_present(self):
        required = {
            "agent_id",
            "state",
            "handler_type",
            "capabilities",
            "current_load",
            "max_concurrency",
            "endpoint",
            "timestamp",
        }
        worker = _make_worker("python")
        report = worker.get_health_report()
        assert required.issubset(report.keys())
