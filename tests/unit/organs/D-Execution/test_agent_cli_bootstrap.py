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
# Test Agent Cli Bootstrap ≡ Test
# 内涵 ≝ {Test, Agent, Cli, Bootstrap}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestAgentCliBootstrap)}
# 功能 ⊢ {Test_Agent, Agent_Cli, Cli_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: test
# status: active
# ---

import json
from pathlib import Path

from nucleus.Z_Spore.interfaces.swarm import WorkerState
from nucleus.Z_Spore.interfaces.worker_context import read_worker_context
from organs.D_Execution.organs.engine import agent_cli_bootstrap as bootstrap_module
from organs.D_Execution.organs.engine.agent_cli_bootstrap import (
    build_agent_cli_handle,
    inject_agent_cli_soul_env,
    prepare_agent_cli_bootstrap,
    resolve_agent_cli_command,
    spawn_agent_cli_process,
)


def test_prepare_agent_cli_bootstrap_writes_context_and_full_prompt(
    tmp_path: Path,
    monkeypatch,
) -> None:
    monkeypatch.setenv("BOS_MCP_ENDPOINT", "http://localhost:8999/mcp")
    monkeypatch.chdir(tmp_path)
    spore = {
        "id": "analyst-spore",
        "command": "echo '{TASK_PROMPT}'",
        "role_id": "analyst",
        "task_id": "task-001",
        "capabilities": ["analysis.*"],
    }
    soul_context = {
        "session_id": "ctrl-sess-1",
        "node_id": "cockpit-root",
        "owner_id": "@Prime",
        "governance_scope": "work-hive",
        "risk_tier": "high",
        "governance_status": "DEGRADED",
        "governance_history": [{"action": "downgrade"}],
        "orchestration": {
            "orchestration_id": "orch-123",
            "goal": "Investigate drift",
            "target": "analyst",
            "input_payload": {"source": "test"},
        },
    }

    bootstrap = prepare_agent_cli_bootstrap(
        spore_config=spore,
        task_prompt="Investigate runtime drift",
        soul_context=soul_context,
        project_root=tmp_path,
        context_dir=tmp_path,
    )

    assert bootstrap.context_file.startswith(str(tmp_path))
    assert Path(bootstrap.context_file).exists()
    assert "## Your Task\nInvestigate runtime drift" in bootstrap.full_prompt
    assert bootstrap.mcp_endpoint == "http://localhost:8999/mcp"

    loaded = read_worker_context(bootstrap.context_file)
    assert loaded.worker_id == bootstrap.worker_id
    assert loaded.task_id == "task-001"
    assert loaded.orchestration_id == "orch-123"
    assert loaded.governance_status == "DEGRADED"


def test_prepare_agent_cli_bootstrap_writes_mcp_config_for_resolved_endpoint(
    tmp_path: Path,
    monkeypatch,
) -> None:
    monkeypatch.setenv("BOS_MCP_ENDPOINT", "http://localhost:8999/mcp")
    monkeypatch.chdir(tmp_path)
    spore = {
        "id": "analyst-spore",
        "command": "echo '{TASK_PROMPT}'",
        "role_id": "analyst",
        "task_id": "task-001",
        "capabilities": ["analysis.*"],
    }

    bootstrap = prepare_agent_cli_bootstrap(
        spore_config=spore,
        task_prompt="Investigate runtime drift",
        project_root=tmp_path,
        context_dir=tmp_path,
    )

    config_path = Path(bootstrap.mcp_config_path)
    assert config_path.exists()
    assert config_path.parent == tmp_path
    mcp_config = json.loads(config_path.read_text())
    assert mcp_config["mcpServers"]["agora"]["url"] == "http://localhost:8999/mcp"


def test_prepare_agent_cli_bootstrap_defaults_context_dir_to_project_tmp(
    tmp_path: Path,
    monkeypatch,
) -> None:
    monkeypatch.chdir(tmp_path)
    spore = {
        "id": "analyst-spore",
        "command": "echo '{TASK_PROMPT}'",
        "role_id": "analyst",
        "task_id": "task-001",
        "capabilities": ["analysis.*"],
    }

    bootstrap = prepare_agent_cli_bootstrap(
        spore_config=spore,
        task_prompt="Investigate runtime drift",
        project_root=tmp_path,
    )

    assert Path(bootstrap.context_file).parent == tmp_path / "tmp"
    assert Path(bootstrap.context_file).exists()


def test_resolve_agent_cli_command_delegates_string_commands() -> None:
    full_prompt = "Analyze runtime drift"
    captured: dict[str, str] = {}

    def build_command(template: str, task_prompt: str) -> list[str]:
        captured["template"] = template
        captured["task_prompt"] = task_prompt
        return ["python3", "-m", "agent", "--prompt", task_prompt]

    cmd = resolve_agent_cli_command(
        spore_config={
            "id": "analyst-spore",
            "command": "python3 -m agent --prompt '{TASK_PROMPT}'",
        },
        full_prompt=full_prompt,
        build_command=build_command,
    )

    assert captured == {
        "template": "python3 -m agent --prompt '{TASK_PROMPT}'",
        "task_prompt": full_prompt,
    }
    assert cmd == ["python3", "-m", "agent", "--prompt", full_prompt]


def test_inject_agent_cli_soul_env_serializes_context() -> None:
    env: dict[str, str] = {}

    inject_agent_cli_soul_env(
        env,
        {
            "role_id": "senior-analyst",
            "persona": "Calm investigator",
            "capabilities": ["analysis", "triage"],
            "constraints": ["read-only"],
        },
    )

    assert env["BOS_SOUL_ROLE_ID"] == "senior-analyst"
    assert env["BOS_SOUL_PERSONA"] == "Calm investigator"
    assert env["BOS_SOUL_CAPABILITIES"] == '["analysis", "triage"]'
    assert env["BOS_SOUL_CONSTRAINTS"] == '["read-only"]'
    assert '"role_id": "senior-analyst"' in env["BOS_SOUL_CONTEXT"]


def test_build_agent_cli_handle_preserves_runtime_fields() -> None:
    class FakeProcess:
        pid = 43210

    process = FakeProcess()
    handle = build_agent_cli_handle(
        worker_id="worker_analyst_1234",
        spore_id="analyst-spore",
        process=process,
        eu_budget=12.5,
        capabilities=["analysis.*"],
        context_file="/tmp/.bos_worker_worker_analyst_1234.json",
        started_at=123.45,
    )

    assert handle.worker_id == "worker_analyst_1234"
    assert handle.spore_id == "analyst-spore"
    assert handle.pid == 43210
    assert handle.state == WorkerState.ACTIVE
    assert handle.eu_budget == 12.5
    assert handle.capabilities == ["analysis.*"]
    assert handle.process is process
    assert handle.context_file == "/tmp/.bos_worker_worker_analyst_1234.json"
    assert handle.started_at == 123.45
    assert handle.last_heartbeat == 123.45


def test_spawn_agent_cli_process_uses_pipe_stdio() -> None:
    captured: dict[str, object] = {}

    class FakeProcess:
        pid = 98765

    def fake_popen(cmd, env=None, stdout=None, stderr=None, cwd=None):
        captured["cmd"] = cmd
        captured["env"] = env
        captured["stdout"] = stdout
        captured["stderr"] = stderr
        captured["cwd"] = cwd
        return FakeProcess()

    process = spawn_agent_cli_process(
        cmd=["python3", "-m", "agent"],
        env={"PATH": "/usr/bin"},
        cwd="/tmp/agent-cli",
        popen=fake_popen,
    )

    assert process.pid == 98765
    assert captured["cmd"] == ["python3", "-m", "agent"]
    assert captured["env"] == {"PATH": "/usr/bin"}
    assert captured["stdout"] is not None
    assert captured["stderr"] is not None
    assert captured["cwd"] == "/tmp/agent-cli"


def test_spawn_agent_cli_process_uses_runtime_popen_lookup(monkeypatch) -> None:
    class FakeProcess:
        pid = 65432

    def fake_popen(cmd, env=None, stdout=None, stderr=None):
        return FakeProcess()

    monkeypatch.setattr(bootstrap_module.subprocess, "Popen", fake_popen)

    process = spawn_agent_cli_process(
        cmd=["/definitely-not-a-real-agent-cli"],
        env={"PATH": "/usr/bin"},
    )

    assert process.pid == 65432
