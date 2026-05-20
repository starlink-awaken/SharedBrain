from __future__ import annotations

"""
---
Type: test
Status: active
Layer: D-Execution
Summary: Unit tests for agent_cli Hatcher handler, _inject_identity, and
  WorkerIdentity — covering External Agent Bootstrap Protocol (D1) and
  SwarmWorker Identity Injection Standard (D2).
Owner: SharedBrain
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test_Hatcher_AgentCli ≡ Test
# 内涵 ≝ {Test, Hatcher, agent_cli, WorkerIdentity, _inject_identity}
# 外延 ≝ {e | e ∈ D-Execution/engine ∧ tests(e, Hatcher.agent_cli)}
# 功能 ⊢ {Bootstrap, ContextFile, EnvInjection, WorkerIdentity, Dispatch}
# =============================================================================

import json
import os
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

# ---------------------------------------------------------------------------
# Imports under test
# ---------------------------------------------------------------------------
from nucleus.Z_Spore.interfaces.swarm import WorkerHandle, WorkerState
from nucleus.Z_Spore.interfaces.worker_context import (
    WorkerIdentity,
    read_worker_context,
)
from organs.D_Execution.organs.engine.hatcher import Hatcher, HatchError

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

_DEFAULT_MCP = "http://localhost:7421/mcp"


def _agent_spore(
    spore_id: str = "analyst-spore",
    command: str | list = "echo '{TASK_PROMPT}'",
    env_whitelist: list[str] | None = None,
    role_id: str = "analyst",
    task_id: str = "task-001",
    session_id: str = "sess-abc",
    capabilities: list[str] | None = None,
) -> dict:
    """Minimal agent_cli spore config."""
    return {
        "id": spore_id,
        "handler_type": "agent_cli",
        "command": command,
        "role_id": role_id,
        "task_id": task_id,
        "session_id": session_id,
        "capabilities": capabilities or ["analysis.*"],
        "cost_class": "low",
        "default_eu_budget": 100.0,
        "hatch_timeout_s": 5.0,
        "env_whitelist": env_whitelist or [],
    }


def _mock_popen(pid: int = 42000) -> MagicMock:
    """Return a MagicMock simulating a running subprocess.Popen."""
    proc = MagicMock()
    proc.pid = pid
    proc.poll.return_value = None  # still running
    proc.stdout = MagicMock()
    proc.stderr = MagicMock()
    return proc


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture()
def hatcher():
    h = Hatcher()
    yield h
    h.shutdown()


@pytest.fixture(autouse=True)
def clean_env():
    """Remove BOS identity vars from env before / after each test."""
    bos_keys = [
        "BOS_WORKER_ID",
        "BOS_ROLE_ID",
        "BOS_TASK_ID",
        "BOS_SESSION_ID",
        "BOS_SOUL_PATH",
        "BOS_MCP_ENDPOINT",
        "BOS_CONTEXT_FILE",
        "BOS_CONTROL_PLANE",
        "BOS_CONTROLLER_SESSION_ID",
        "BOS_CONTROLLER_NODE_ID",
        "CLAUDE_MCP_CONFIG",
    ]
    saved = {k: os.environ.pop(k, None) for k in bos_keys}
    yield
    # Restore (pop stale values first)
    for k in bos_keys:
        os.environ.pop(k, None)
    for k, v in saved.items():
        if v is not None:
            os.environ[k] = v


# ===========================================================================
# WorkerIdentity tests (D2)
# ===========================================================================


class TestWorkerIdentity:
    """Tests for the WorkerIdentity dataclass and from_env() classmethod."""

    def test_dataclass_fields_exist(self):
        identity = WorkerIdentity(
            worker_id="w-001",
            role_id="analyst",
            task_id="task-001",
            session_id="sess-abc",
            soul_path="/project/docs/archive/root_cleanup_20260428/SOUL.md",
        )
        assert identity.worker_id == "w-001"
        assert identity.role_id == "analyst"
        assert identity.task_id == "task-001"
        assert identity.session_id == "sess-abc"
        assert identity.soul_path == "/project/docs/archive/root_cleanup_20260428/SOUL.md"

    def test_mcp_endpoint_defaults_empty(self):
        identity = WorkerIdentity(
            worker_id="w-001",
            role_id="r",
            task_id="t",
            session_id="s",
            soul_path="/docs/archive/root_cleanup_20260428/SOUL.md",
        )
        assert identity.mcp_endpoint == ""

    def test_context_file_defaults_empty(self):
        identity = WorkerIdentity(
            worker_id="w-001",
            role_id="r",
            task_id="t",
            session_id="s",
            soul_path="/docs/archive/root_cleanup_20260428/SOUL.md",
        )
        assert identity.context_file == ""

    def test_from_env_reads_all_standard_vars(self):
        os.environ["BOS_WORKER_ID"] = "w-env-001"
        os.environ["BOS_ROLE_ID"] = "analyst"
        os.environ["BOS_TASK_ID"] = "task-env-001"
        os.environ["BOS_SESSION_ID"] = "sess-env"
        os.environ["BOS_SOUL_PATH"] = "/tmp/docs/archive/root_cleanup_20260428/SOUL.md"

        identity = WorkerIdentity.from_env()

        assert identity.worker_id == "w-env-001"
        assert identity.role_id == "analyst"
        assert identity.task_id == "task-env-001"
        assert identity.session_id == "sess-env"
        assert identity.soul_path == "/tmp/docs/archive/root_cleanup_20260428/SOUL.md"

    def test_from_env_reads_mcp_endpoint(self):
        os.environ["BOS_MCP_ENDPOINT"] = "http://localhost:9999/mcp"
        identity = WorkerIdentity.from_env()
        assert identity.mcp_endpoint == "http://localhost:9999/mcp"

    def test_from_env_reads_context_file(self):
        os.environ["BOS_CONTEXT_FILE"] = "/tmp/.bos_worker_test.json"
        identity = WorkerIdentity.from_env()
        assert identity.context_file == "/tmp/.bos_worker_test.json"

    def test_from_env_empty_when_vars_missing(self):
        identity = WorkerIdentity.from_env()
        assert identity.worker_id == ""
        assert identity.role_id == ""
        assert identity.mcp_endpoint == ""
        assert identity.context_file == ""


# ===========================================================================
# _inject_identity tests (D2)
# ===========================================================================


class TestInjectIdentity:
    """Tests for Hatcher._inject_identity() across all three handler types."""

    def test_injects_worker_id(self, hatcher):
        env: dict = {}
        hatcher._inject_identity("worker_abc", {"id": "test-spore"}, env)
        assert env["BOS_WORKER_ID"] == "worker_abc"

    def test_injects_role_id_from_spore(self, hatcher):
        env: dict = {}
        hatcher._inject_identity("w-1", {"id": "my-spore", "role_id": "coder"}, env)
        assert env["BOS_ROLE_ID"] == "coder"

    def test_injects_role_id_falls_back_to_spore_id(self, hatcher):
        env: dict = {}
        hatcher._inject_identity("w-1", {"id": "fallback-spore"}, env)
        assert env["BOS_ROLE_ID"] == "fallback-spore"

    def test_injects_task_id_from_spore(self, hatcher):
        env: dict = {}
        hatcher._inject_identity("w-1", {"id": "s", "task_id": "task-custom"}, env)
        assert env["BOS_TASK_ID"] == "task-custom"

    def test_injects_task_id_default_from_worker_id(self, hatcher):
        env: dict = {}
        hatcher._inject_identity("worker_abcdef12", {"id": "s"}, env)
        assert env["BOS_TASK_ID"].startswith("task-")

    def test_injects_session_id_from_spore(self, hatcher):
        env: dict = {}
        hatcher._inject_identity("w-1", {"id": "s", "session_id": "sess-xyz"}, env)
        assert env["BOS_SESSION_ID"] == "sess-xyz"

    def test_injects_session_id_from_env_var(self, hatcher):
        os.environ["BOS_SESSION_ID"] = "sess-from-env"
        env: dict = {}
        hatcher._inject_identity("w-1", {"id": "s"}, env)
        assert env["BOS_SESSION_ID"] == "sess-from-env"

    def test_injects_soul_path(self, hatcher):
        env: dict = {}
        hatcher._inject_identity("w-1", {"id": "s"}, env, soul_context={"role_id": "test-role"})
        assert "BOS_SOUL_PATH" in env
        assert env["BOS_SOUL_PATH"].endswith("docs/archive/root_cleanup_20260428/SOUL.md")

    def test_does_not_inject_mcp_endpoint_by_default(self, hatcher):
        env: dict = {}
        hatcher._inject_identity("w-1", {"id": "s"}, env)
        assert "BOS_MCP_ENDPOINT" not in env

    def test_injects_mcp_endpoint_when_provided(self, hatcher):
        env: dict = {}
        hatcher._inject_identity("w-1", {"id": "s"}, env, mcp_endpoint="http://host:1234/mcp")
        assert env["BOS_MCP_ENDPOINT"] == "http://host:1234/mcp"

    def test_does_not_inject_context_file_by_default(self, hatcher):
        env: dict = {}
        hatcher._inject_identity("w-1", {"id": "s"}, env)
        assert "BOS_CONTEXT_FILE" not in env

    def test_injects_context_file_when_provided(self, hatcher):
        env: dict = {}
        hatcher._inject_identity("w-1", {"id": "s"}, env, context_file="/tmp/ctx.json")
        assert env["BOS_CONTEXT_FILE"] == "/tmp/ctx.json"

    def test_injects_cockpit_control_plane_metadata(self, hatcher):
        env: dict = {}
        hatcher._inject_identity(
            "w-1",
            {"id": "s"},
            env,
            soul_context={
                "cockpit_mode": True,
                "session_id": "sess-cockpit",
                "node_id": "cockpit-node",
            },
        )
        assert env["BOS_CONTROL_PLANE"] == "cockpit"
        assert env["BOS_CONTROLLER_SESSION_ID"] == "sess-cockpit"
        assert env["BOS_CONTROLLER_NODE_ID"] == "cockpit-node"

    def test_agent_cli_context_contains_onboarding_payload(self, hatcher, tmp_path):
        spore = _agent_spore(command=["/usr/bin/env", "true"])
        soul_context = {
            "role_id": "digital-twin",
            "node_id": "cockpit-node",
            "owner_id": "@Prime",
            "governance_scope": "cockpit",
            "cockpit_mode": True,
            "session_id": "sess-cockpit",
        }

        with patch("organs.D_Execution.organs.engine.hatcher.core.subprocess.Popen", return_value=_mock_popen()):
            handle = hatcher._hatch_agent_cli(
                spore,
                task_prompt="Do the thing",
                eu_budget=10.0,
                soul_context=soul_context,
            )

        loaded = read_worker_context(handle.context_file)
        assert loaded.onboarding_channel == "agent_cli"
        assert loaded.onboarding_payload["control_plane"] == "cockpit"
        assert loaded.onboarding_payload["controller_session_id"] == "sess-cockpit"

    def test_agent_cli_context_contains_collective_orchestration_payload(self, hatcher):
        spore = _agent_spore(command=["/usr/bin/env", "true"], role_id="work-assistant")
        soul_context = {
            "role_id": "digital-twin",
            "node_id": "cockpit-node",
            "owner_id": "@Prime",
            "governance_scope": "cockpit",
            "governance_status": "DEGRADED",
            "governance_history": [
                {
                    "action": "DOWNGRADE",
                    "actor_id": "queen-governor",
                    "reason": "safe mode",
                }
            ],
            "cockpit_mode": True,
            "session_id": "sess-cockpit",
        }

        with patch("organs.D_Execution.organs.engine.hatcher.core.subprocess.Popen", return_value=_mock_popen()):
            handle = hatcher._hatch_agent_cli(
                spore,
                task_prompt="Draft the plan",
                eu_budget=10.0,
                soul_context=soul_context,
            )

        loaded = read_worker_context(handle.context_file)
        assert loaded.governance_status == "DEGRADED"
        assert loaded.governance_history == [
            {
                "action": "DOWNGRADE",
                "actor_id": "queen-governor",
                "reason": "safe mode",
            }
        ]
        assert loaded.onboarding_payload["governance_status"] == "DEGRADED"
        assert loaded.orchestration_target == "work-assistant"
        assert loaded.orchestration_goal == "Draft the plan"
        assert loaded.orchestration_payload["goal"] == "Draft the plan"
        assert loaded.orchestration_payload["control_plane"] == "cockpit"

    def test_agent_cli_context_prefers_orchestration_hint_from_soul_context(self, hatcher):
        spore = _agent_spore(command=["/usr/bin/env", "true"], role_id="work-assistant")
        soul_context = {
            "role_id": "digital-twin",
            "node_id": "cockpit-node",
            "owner_id": "@Prime",
            "governance_scope": "cockpit",
            "cockpit_mode": True,
            "session_id": "sess-cockpit",
            "orchestration": {
                "goal": "Dispatch plan from dispatcher",
                "target": "agent.cli.work",
                "input_payload": {
                    "dispatch_capability": "agent.cli.work",
                    "dispatch_eu_budget": 2.5,
                },
            },
        }

        with patch("organs.D_Execution.organs.engine.hatcher.core.subprocess.Popen", return_value=_mock_popen()):
            handle = hatcher._hatch_agent_cli(
                spore,
                task_prompt="Draft the plan",
                eu_budget=10.0,
                soul_context=soul_context,
            )

        loaded = read_worker_context(handle.context_file)
        assert loaded.orchestration_target == "agent.cli.work"
        assert loaded.orchestration_payload["goal"] == "Dispatch plan from dispatcher"
        assert loaded.orchestration_payload["input_payload"] == {
            "dispatch_capability": "agent.cli.work",
            "dispatch_eu_budget": 2.5,
        }


# ===========================================================================
# _hatch_agent_cli tests (D1)
# ===========================================================================


class TestHatchAgentCli:
    """Tests for Hatcher._hatch_agent_cli() — External Agent Bootstrap Protocol."""

    @patch("subprocess.Popen")
    def test_returns_worker_handle(self, mock_popen, hatcher):
        mock_popen.return_value = _mock_popen()
        spore = _agent_spore()
        handle = hatcher._hatch_agent_cli(spore, "test task", 100.0)
        assert isinstance(handle, WorkerHandle)

    @patch("subprocess.Popen")
    def test_handle_state_is_active(self, mock_popen, hatcher):
        mock_popen.return_value = _mock_popen(pid=55000)
        handle = hatcher._hatch_agent_cli(_agent_spore(), "task", 50.0)
        assert handle.state == WorkerState.ACTIVE

    @patch("subprocess.Popen")
    def test_handle_pid_matches_popen(self, mock_popen, hatcher):
        mock_popen.return_value = _mock_popen(pid=77777)
        handle = hatcher._hatch_agent_cli(_agent_spore(), "task", 50.0)
        assert handle.pid == 77777

    @patch("subprocess.Popen")
    def test_context_file_written(self, mock_popen, hatcher, tmp_path):
        mock_popen.return_value = _mock_popen()
        spore = _agent_spore(spore_id="ctx-test")

        handle = hatcher._hatch_agent_cli(spore, "task", 10.0)

        assert handle.context_file != ""
        assert Path(handle.context_file).exists(), f"Context file not found: {handle.context_file}"
        # Cleanup
        Path(handle.context_file).unlink(missing_ok=True)

    @patch("subprocess.Popen")
    def test_context_file_contains_valid_json(self, mock_popen, hatcher):
        mock_popen.return_value = _mock_popen()
        handle = hatcher._hatch_agent_cli(_agent_spore(), "task", 10.0)

        ctx_path = handle.context_file
        assert ctx_path
        data = json.loads(Path(ctx_path).read_text())
        assert "worker_id" in data
        assert "role_id" in data
        assert "task_id" in data
        assert "mcp_endpoint" in data
        assert "soul_md_path" in data
        assert "task_payload" in data
        Path(ctx_path).unlink(missing_ok=True)

    @patch("subprocess.Popen")
    def test_context_file_path_contains_worker_id(self, mock_popen, hatcher):
        mock_popen.return_value = _mock_popen()
        handle = hatcher._hatch_agent_cli(_agent_spore(), "task", 10.0)

        assert handle.worker_id in handle.context_file
        Path(handle.context_file).unlink(missing_ok=True)

    @patch("subprocess.Popen")
    def test_context_file_worker_id_matches_handle(self, mock_popen, hatcher):
        mock_popen.return_value = _mock_popen()
        handle = hatcher._hatch_agent_cli(_agent_spore(), "task", 10.0)

        data = json.loads(Path(handle.context_file).read_text())
        assert data["worker_id"] == handle.worker_id
        Path(handle.context_file).unlink(missing_ok=True)

    @patch("subprocess.Popen")
    def test_context_file_task_payload_contains_spore(self, mock_popen, hatcher):
        mock_popen.return_value = _mock_popen()
        spore = _agent_spore(spore_id="payload-test")
        handle = hatcher._hatch_agent_cli(spore, "task", 10.0)

        data = json.loads(Path(handle.context_file).read_text())
        payload = data["task_payload"]
        assert payload.get("id") == "payload-test"
        Path(handle.context_file).unlink(missing_ok=True)

    @patch("subprocess.Popen")
    def test_context_file_persists_not_cleaned_up(self, mock_popen, hatcher):
        """Context file must persist after hatch — agent reads it post-spawn."""
        mock_popen.return_value = _mock_popen()
        handle = hatcher._hatch_agent_cli(_agent_spore(), "task", 10.0)

        # File should still exist — Hatcher never deletes it
        assert Path(handle.context_file).exists()
        Path(handle.context_file).unlink(missing_ok=True)

    @patch("subprocess.Popen")
    def test_env_var_bos_worker_id_injected(self, mock_popen, hatcher):
        captured_env: dict = {}

        def capture_popen(cmd, env=None, **kwargs):
            captured_env.update(env or {})
            return _mock_popen()

        mock_popen.side_effect = capture_popen
        handle = hatcher._hatch_agent_cli(_agent_spore(), "task", 10.0)

        assert "BOS_WORKER_ID" in captured_env
        assert captured_env["BOS_WORKER_ID"] == handle.worker_id
        Path(handle.context_file).unlink(missing_ok=True)

    @patch("subprocess.Popen")
    def test_env_var_bos_mcp_endpoint_injected(self, mock_popen, hatcher):
        captured_env: dict = {}

        def capture_popen(cmd, env=None, **kwargs):
            captured_env.update(env or {})
            return _mock_popen()

        mock_popen.side_effect = capture_popen
        handle = hatcher._hatch_agent_cli(_agent_spore(), "task", 10.0)

        assert "BOS_MCP_ENDPOINT" in captured_env
        assert captured_env["BOS_MCP_ENDPOINT"].startswith("http://")
        Path(handle.context_file).unlink(missing_ok=True)

    @patch("subprocess.Popen")
    def test_env_var_bos_context_file_injected(self, mock_popen, hatcher):
        captured_env: dict = {}

        def capture_popen(cmd, env=None, **kwargs):
            captured_env.update(env or {})
            return _mock_popen()

        mock_popen.side_effect = capture_popen
        handle = hatcher._hatch_agent_cli(_agent_spore(), "task", 10.0)

        assert "BOS_CONTEXT_FILE" in captured_env
        assert captured_env["BOS_CONTEXT_FILE"] == handle.context_file
        Path(handle.context_file).unlink(missing_ok=True)

    @patch("subprocess.Popen")
    def test_env_var_claude_mcp_config_injected_with_worker_specific_path(self, mock_popen, hatcher):
        captured_env: dict = {}

        def capture_popen(cmd, env=None, **kwargs):
            captured_env.update(env or {})
            return _mock_popen()

        mock_popen.side_effect = capture_popen
        handle = hatcher._hatch_agent_cli(_agent_spore(), "task", 10.0)

        expected = str(Path(handle.context_file).parent / f".mcp.{handle.worker_id}.json")
        assert captured_env.get("CLAUDE_MCP_CONFIG") == expected
        Path(handle.context_file).unlink(missing_ok=True)

    @patch("subprocess.Popen")
    def test_hatch_agent_cli_uses_context_dir_as_child_cwd(self, mock_popen, hatcher):
        captured: dict[str, object] = {}

        def capture_popen(cmd, env=None, stdout=None, stderr=None, cwd=None):
            captured["cwd"] = cwd
            return _mock_popen()

        mock_popen.side_effect = capture_popen
        handle = hatcher._hatch_agent_cli(_agent_spore(), "task", 10.0)

        assert captured["cwd"] == str(Path(handle.context_file).parent)
        Path(handle.context_file).unlink(missing_ok=True)

    @patch("subprocess.Popen")
    def test_env_var_bos_role_id_injected(self, mock_popen, hatcher):
        captured_env: dict = {}

        def capture_popen(cmd, env=None, **kwargs):
            captured_env.update(env or {})
            return _mock_popen()

        mock_popen.side_effect = capture_popen
        handle = hatcher._hatch_agent_cli(_agent_spore(role_id="custom-analyst"), "task", 10.0)

        assert captured_env.get("BOS_ROLE_ID") == "custom-analyst"
        Path(handle.context_file).unlink(missing_ok=True)

    @patch("subprocess.Popen")
    def test_mcp_endpoint_defaults_when_env_not_set(self, mock_popen, hatcher):
        """When BOS_MCP_ENDPOINT is not set, defaults to http://localhost:7421/mcp."""
        os.environ.pop("BOS_MCP_ENDPOINT", None)
        captured_env: dict = {}

        def capture_popen(cmd, env=None, **kwargs):
            captured_env.update(env or {})
            return _mock_popen()

        mock_popen.side_effect = capture_popen
        handle = hatcher._hatch_agent_cli(_agent_spore(), "task", 10.0)

        assert captured_env.get("BOS_MCP_ENDPOINT") == _DEFAULT_MCP
        Path(handle.context_file).unlink(missing_ok=True)

    @patch("subprocess.Popen")
    def test_mcp_endpoint_from_env_var(self, mock_popen, hatcher):
        os.environ["BOS_MCP_ENDPOINT"] = "http://custom:9000/mcp"
        captured_env: dict = {}

        def capture_popen(cmd, env=None, **kwargs):
            captured_env.update(env or {})
            return _mock_popen()

        mock_popen.side_effect = capture_popen
        handle = hatcher._hatch_agent_cli(_agent_spore(), "task", 10.0)

        assert captured_env.get("BOS_MCP_ENDPOINT") == "http://custom:9000/mcp"
        Path(handle.context_file).unlink(missing_ok=True)

    @patch("subprocess.Popen")
    def test_raises_value_error_when_command_missing(self, mock_popen, hatcher):
        spore = _agent_spore()
        del spore["command"]
        with pytest.raises(ValueError, match="missing the 'command' key"):
            hatcher._hatch_agent_cli(spore, "task", 10.0)

    @patch("subprocess.Popen")
    def test_raises_hatch_error_when_command_not_found(self, mock_popen, hatcher):
        mock_popen.side_effect = FileNotFoundError("No such file")
        spore = _agent_spore(command="/nonexistent/agent")
        with pytest.raises(HatchError):
            hatcher._hatch_agent_cli(spore, "task", 10.0)

    @patch("subprocess.Popen")
    def test_command_list_passed_directly(self, mock_popen, hatcher):
        captured_cmds: list = []

        def capture_popen(cmd, env=None, **kwargs):
            captured_cmds.append(cmd)
            return _mock_popen()

        mock_popen.side_effect = capture_popen
        spore = _agent_spore(command=["python3", "-m", "agent", "--mode", "cli"])
        handle = hatcher._hatch_agent_cli(spore, "task", 10.0)

        assert captured_cmds[0] == ["python3", "-m", "agent", "--mode", "cli"]
        Path(handle.context_file).unlink(missing_ok=True)

    @patch("subprocess.Popen")
    def test_soul_context_injected_when_provided(self, mock_popen, hatcher):
        captured_env: dict = {}

        def capture_popen(cmd, env=None, **kwargs):
            captured_env.update(env or {})
            return _mock_popen()

        mock_popen.side_effect = capture_popen
        soul = {"role_id": "sr", "persona": "Alice", "capabilities": ["c1"]}
        handle = hatcher._hatch_agent_cli(_agent_spore(), "task", 10.0, soul_context=soul)

        assert captured_env.get("BOS_SOUL_ROLE_ID") == "sr"
        assert captured_env.get("BOS_SOUL_PERSONA") == "Alice"
        Path(handle.context_file).unlink(missing_ok=True)


# ===========================================================================
# hatch() dispatch for agent_cli (D1)
# ===========================================================================


class TestHatchDispatch:
    """Tests for hatch() routing to _hatch_agent_cli."""

    @patch("subprocess.Popen")
    def test_hatch_routes_agent_cli_handler_type(self, mock_popen, hatcher):
        mock_popen.return_value = _mock_popen(pid=12345)
        spore = _agent_spore()
        handle = hatcher.hatch(spore, "dispatch task", 100.0)
        assert isinstance(handle, WorkerHandle)
        assert handle.state == WorkerState.ACTIVE
        Path(handle.context_file).unlink(missing_ok=True)

    def test_hatch_raises_for_unknown_handler_type(self, hatcher):
        spore = {"id": "bad", "handler_type": "unknown_type"}
        with pytest.raises(ValueError, match="Unsupported handler_type"):
            hatcher.hatch(spore, "task", 10.0)

    @patch("subprocess.Popen")
    def test_hatch_agent_cli_worker_tracked_in_handles(self, mock_popen, hatcher):
        mock_popen.return_value = _mock_popen(pid=88888)
        spore = _agent_spore()
        handle = hatcher.hatch(spore, "task", 100.0)

        assert handle.worker_id in hatcher._handles
        Path(handle.context_file).unlink(missing_ok=True)

    @patch("subprocess.Popen")
    def test_hatch_agent_cli_worker_id_unique_per_call(self, mock_popen, hatcher):
        mock_popen.return_value = _mock_popen()
        spore = _agent_spore()

        handle1 = hatcher.hatch(spore, "task1", 10.0)
        handle2 = hatcher.hatch(spore, "task2", 10.0)

        assert handle1.worker_id != handle2.worker_id
        Path(handle1.context_file).unlink(missing_ok=True)
        Path(handle2.context_file).unlink(missing_ok=True)

    @patch("subprocess.Popen")
    def test_hatch_agent_cli_context_file_readable_by_bootstrap(self, mock_popen, hatcher):
        """Simulate the external agent bootstrap: read ctx from BOS_CONTEXT_FILE."""
        mock_popen.return_value = _mock_popen()
        captured_env: dict = {}

        def capture_popen(cmd, env=None, **kwargs):
            captured_env.update(env or {})
            return _mock_popen()

        mock_popen.side_effect = capture_popen
        handle = hatcher.hatch(_agent_spore(), "bootstrap task", 50.0)

        # Simulate external agent reading its context
        ctx_path = captured_env.get("BOS_CONTEXT_FILE", "")
        assert ctx_path, "BOS_CONTEXT_FILE not injected"

        ctx_data = json.loads(Path(ctx_path).read_text())
        assert ctx_data["worker_id"] == handle.worker_id
        assert ctx_data["mcp_endpoint"].startswith("http://")
        assert ctx_data["soul_md_path"].endswith("docs/archive/root_cleanup_20260428/SOUL.md")

        # Verify context can be read via read_worker_context
        wc = read_worker_context(ctx_path)
        assert wc.worker_id == handle.worker_id
        assert wc.mcp_endpoint == ctx_data["mcp_endpoint"]

        Path(ctx_path).unlink(missing_ok=True)
