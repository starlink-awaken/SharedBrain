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
# Test Hatch Runtime ≡ Test
# 内涵 ≝ {Test, Hatch, Runtime}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestHatchRuntime)}
# 功能 ⊢ {Test_Hatch, Hatch_Runtime, Runtime_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: test
# status: active
# ---

from nucleus.Z_Spore.interfaces.swarm import WorkerState
from organs.D_Execution.organs.engine import hatch_runtime as hatch_runtime_module
from organs.D_Execution.organs.engine.hatch_runtime import (
    WorkerProcessExitedError,
    build_active_worker_handle,
    inject_soul_env,
    spawn_worker_process,
    wait_for_worker_process_start,
)


def test_build_active_worker_handle_projects_runtime_fields() -> None:
    class FakeProcess:
        pid = 24680

    process = FakeProcess()
    handle = build_active_worker_handle(
        worker_id="worker_runtime_1234",
        spore_id="runtime-spore",
        pid=process.pid,
        eu_budget=21.0,
        capabilities=["runtime.*"],
        process=process,
        context_file="/tmp/runtime-ctx.json",
        started_at=456.78,
    )

    assert handle.worker_id == "worker_runtime_1234"
    assert handle.spore_id == "runtime-spore"
    assert handle.pid == 24680
    assert handle.state == WorkerState.ACTIVE
    assert handle.eu_budget == 21.0
    assert handle.capabilities == ["runtime.*"]
    assert handle.process is process
    assert handle.context_file == "/tmp/runtime-ctx.json"
    assert handle.started_at == 456.78
    assert handle.last_heartbeat == 456.78


def test_inject_soul_env_serializes_context() -> None:
    env: dict[str, str] = {}

    inject_soul_env(
        env,
        {
            "role_id": "runtime-analyst",
            "persona": "Steady operator",
            "capabilities": ["runtime", "triage"],
            "constraints": ["read-only"],
        },
    )

    assert env["BOS_SOUL_ROLE_ID"] == "runtime-analyst"
    assert env["BOS_SOUL_PERSONA"] == "Steady operator"
    assert env["BOS_SOUL_CAPABILITIES"] == '["runtime", "triage"]'
    assert env["BOS_SOUL_CONSTRAINTS"] == '["read-only"]'
    assert '"role_id": "runtime-analyst"' in env["BOS_SOUL_CONTEXT"]


def test_spawn_worker_process_uses_runtime_popen_lookup_and_pipe_stdio(monkeypatch) -> None:
    captured: dict[str, object] = {}

    class FakeProcess:
        pid = 13579

    def fake_popen(cmd, env=None, stdout=None, stderr=None):
        captured["cmd"] = cmd
        captured["env"] = env
        captured["stdout"] = stdout
        captured["stderr"] = stderr
        return FakeProcess()

    monkeypatch.setattr(hatch_runtime_module.subprocess, "Popen", fake_popen)

    process = spawn_worker_process(
        cmd=["python3", "-m", "worker"],
        env={"PATH": "/usr/bin"},
    )

    assert process.pid == 13579
    assert captured["cmd"] == ["python3", "-m", "worker"]
    assert captured["env"] == {"PATH": "/usr/bin"}
    assert captured["stdout"] is not None
    assert captured["stderr"] is not None


def test_wait_for_worker_process_start_raises_with_stderr_context() -> None:
    class FakeStream:
        def __init__(self, data: bytes) -> None:
            self._data = data

        def read(self) -> bytes:
            return self._data

    class FakeProcess:
        def __init__(self) -> None:
            self.stdout = FakeStream(b"stdout text")
            self.stderr = FakeStream(b"stderr text")

        def poll(self) -> int | None:
            return 17

        def kill(self) -> None:
            raise AssertionError("kill should not run on immediate exit")

    process = FakeProcess()

    try:
        wait_for_worker_process_start(
            process=process,
            worker_id="worker_runtime_1234",
            hatch_timeout=1.0,
            monotonic=lambda: 0.0,
            sleep=lambda _: None,
            poll_interval_s=0.01,
        )
    except WorkerProcessExitedError as exc:
        assert exc.returncode == 17
        assert "stderr text" in exc.stderr
        assert "stdout text" in exc.stdout
    else:
        raise AssertionError("Expected WorkerProcessExitedError")
