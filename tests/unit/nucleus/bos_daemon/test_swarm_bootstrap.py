from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Microkernel/infrastructure/bos_daemon/AGENTS.md
Layer: L3
Summary: Focused regressions for bos_daemon swarm bootstrap and passive worker processing.
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Swarm Bootstrap ≡ Test
# 内涵 ≝ {Test, Swarm, Bootstrap}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSwarmBootstrap)}
# 功能 ⊢ {Test_Swarm, Swarm_Bootstrap, Bootstrap_Init}
# =============================================================================



import importlib
import sys
import types

import pytest


def _install_swarm_bootstrap_fakes(
    monkeypatch: pytest.MonkeyPatch, *, forge_exception: Exception | None = None
):
    module = importlib.import_module("nucleus.Z_Microkernel.infrastructure.bos_daemon.swarm")

    sent_messages: list[dict[str, object]] = []
    acked_messages: list[str] = []
    heartbeat_calls: list[tuple[str, dict[str, object]]] = []
    forge_calls: list[dict[str, object]] = []
    state = {"receive_calls": 0}
    captured: dict[str, object] = {}

    class _FakeRegistry:
        def register(self, _card: object) -> None:
            pass

        def heartbeat(self, worker_id: str, payload: dict[str, object]) -> None:
            heartbeat_calls.append((worker_id, payload))

    class _FakeAgentCard:
        def __init__(self, **kwargs: object) -> None:
            self.kwargs = kwargs

    def _agent_receive(*, target: str) -> list[dict[str, object]]:
        if state["receive_calls"] == 0:
            state["receive_calls"] += 1
            return [
                {
                    "id": "msg-1",
                    "source": "caller-1",
                    "summary": "demo task",
                    "phase": "execute",
                }
            ]
        raise StopIteration("worker complete")

    def _agent_send(**kwargs: object) -> None:
        sent_messages.append(kwargs)

    def _agent_ack(message_id: str) -> None:
        acked_messages.append(message_id)

    bridge_module = types.ModuleType("bos_agent_router_bridge")
    bridge_module.agent_ack = _agent_ack
    bridge_module.agent_receive = _agent_receive
    bridge_module.agent_send = _agent_send

    capability_module = types.ModuleType("capability_registry")
    capability_module.AgentCard = _FakeAgentCard
    capability_module.CapabilityRegistry = _FakeRegistry

    monkeypatch.setitem(
        sys.modules,
        "nucleus.Z_Microkernel.mesh.protocols.bos_agent_router_bridge",
        bridge_module,
    )
    monkeypatch.setitem(
        sys.modules,
        "nucleus.Z_Microkernel.organs.capability_registry",
        capability_module,
    )

    forge_module = types.ModuleType("evolution_forge")

    class _FakeForge:
        def evaluate_and_update_roster(self, **kwargs: object) -> None:
            if forge_exception is not None:
                raise forge_exception
            forge_calls.append(kwargs)

    forge_module.global_forge = _FakeForge()
    monkeypatch.setitem(sys.modules, "organs.D_Genesis.organs.evolution_forge", forge_module)

    class _FakePool:
        def __init__(self, size: int = 2) -> None:
            captured["pool_size"] = size

        def start(self, target, args=()) -> None:  # type: ignore[no-untyped-def]
            captured["target"] = target
            captured["args"] = args

        def monitor(self) -> None:
            captured["monitor_called"] = True

    class _FakeThread:
        def __init__(self, *, target, daemon: bool, name: str) -> None:  # type: ignore[no-untyped-def]
            captured["thread_target"] = target
            captured["thread_name"] = name
            captured["thread_daemon"] = daemon

        def start(self) -> None:
            captured["thread_started"] = True

    class _FakeLifecycleManager:
        pass

    class _FakeCliAvatarWorker:
        def __init__(
            self,
            *,
            worker_id: str,
            cli_command: list[str],
            persona: str,
            capabilities: list[str],
        ) -> None:
            self.worker_id = worker_id
            self.cli_command = cli_command
            self.persona = persona
            self.capabilities = capabilities

        def start(self) -> None:
            sent_messages.append({"cli_worker_started": self.worker_id})

    def _fake_import(name: str) -> object:
        if name == "organs.D_Execution.organs.swarm_lifecycle_manager":
            return types.SimpleNamespace(SwarmLifecycleManager=_FakeLifecycleManager)
        if name == "organs.D_Execution.organs.engine.cli_avatar_worker":
            return types.SimpleNamespace(CliAvatarWorker=_FakeCliAvatarWorker)
        if name == "nucleus.Z_Microkernel.mesh.synapse.router":

            def _fake_get_router():
                return types.SimpleNamespace(
                    route=lambda envelope: (True, f"routed: {envelope.payload.get('task', '')}"),
                )

            return types.SimpleNamespace(get_synapse_router=_fake_get_router)
        if name == "nucleus.Z_Microkernel.mesh.synapse.registry":
            return types.SimpleNamespace(
                get_synapse_registry=lambda: types.SimpleNamespace(list_all=lambda: []),
            )
        raise AssertionError(name)

    monkeypatch.setattr(module, "WorkerProcessPool", _FakePool)
    monkeypatch.setattr(module.threading, "Thread", _FakeThread)
    monkeypatch.setattr(module.importlib, "import_module", _fake_import)
    monkeypatch.setattr(module.time, "sleep", lambda _seconds: None)

    module._swarm_manager = None
    module._cli_workers = []
    module._process_pool = None

    return module, captured, sent_messages, acked_messages, heartbeat_calls, forge_calls


def test_start_swarm_standby_workers_processes_one_message(monkeypatch: pytest.MonkeyPatch) -> None:
    (
        module,
        captured,
        sent_messages,
        acked_messages,
        heartbeat_calls,
        forge_calls,
    ) = _install_swarm_bootstrap_fakes(monkeypatch)

    module.start_swarm_standby_workers()

    worker_target = captured["target"]
    assert callable(worker_target)

    with pytest.raises(StopIteration, match="worker complete"):
        worker_target("worker_p_0", "B-OS General Worker", ["infra.any", "core.exec"])

    assert heartbeat_calls
    assert heartbeat_calls[0] == ("worker_p_0", {"current_load": 0})
    assert acked_messages == ["msg-1"]
    assert forge_calls and forge_calls[0]["msg_id"] == "msg-1"
    assert any(msg.get("target") == "caller-1" for msg in sent_messages if "target" in msg)


def test_start_swarm_standby_workers_bubbles_forge_runtime_errors(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    module, captured, _sent, _acked, _heartbeats, _forge_calls = _install_swarm_bootstrap_fakes(
        monkeypatch,
        forge_exception=RuntimeError("forge boom"),
    )

    module.start_swarm_standby_workers()

    worker_target = captured["target"]
    assert callable(worker_target)

    with pytest.raises(RuntimeError, match="forge boom"):
        worker_target("worker_p_0", "B-OS General Worker", ["infra.any", "core.exec"])


def test_execute_swarm_task_import_failure_returns_explicit_non_success(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """When RoleExecutionEngine is unavailable, the task reports non-success."""
    module = importlib.import_module(
        "nucleus.Z_Microkernel.infrastructure.bos_daemon.swarm",
    )

    # Ensure the engine import will fail (the typical CI environment)
    monkeypatch.setitem(
        sys.modules,
        "nucleus.Z_Microkernel.orchestrator.role_execution_engine",
        None,
    )

    msg = {"id": "msg-t1", "source": "test", "summary": "unit test task", "phase": "execute"}
    content, elapsed = module._execute_swarm_task("worker_test", msg)

    assert "NOT-EXECUTED" in content
    assert "RoleExecutionEngine import/init failed" in content
    assert "worker_test" in content
    assert "unit test task" in content
    # Should complete near-instantly (< 1 s) — no sleep
    assert elapsed < 1.0


def test_execute_swarm_task_init_failure_returns_explicit_non_success(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """When RoleExecutionEngine initialisation fails, the task reports non-success."""
    module = importlib.import_module(
        "nucleus.Z_Microkernel.infrastructure.bos_daemon.swarm",
    )

    class _BrokenEngine:
        def __init__(self) -> None:
            raise TypeError("bad init")

    engine_mod = types.ModuleType("role_execution_engine")
    engine_mod.RoleExecutionEngine = _BrokenEngine  # type: ignore[attr-defined]
    monkeypatch.setitem(
        sys.modules,
        "nucleus.Z_Microkernel.orchestrator.role_execution_engine",
        engine_mod,
    )

    msg = {"id": "msg-t1b", "source": "test", "summary": "init failure task", "phase": "execute"}
    content, elapsed = module._execute_swarm_task("worker_init", msg)

    assert "NOT-EXECUTED" in content
    assert "RoleExecutionEngine import/init failed" in content
    assert "TypeError" in content
    assert "bad init" in content
    assert elapsed < 1.0


def test_execute_swarm_task_uses_engine_when_available(monkeypatch: pytest.MonkeyPatch) -> None:
    """When RoleExecutionEngine is importable, _execute_swarm_task dispatches
    through it and returns the engine's output."""
    module = importlib.import_module(
        "nucleus.Z_Microkernel.infrastructure.bos_daemon.swarm",
    )

    class _FakeResult:
        output = "engine produced this result"

    class _FakeSession:
        session_id = "fake-session-id"

    class _FakeEngine:
        def create_session(self, role_id: str, eu_budget: float = 100.0) -> _FakeSession:
            return _FakeSession()

        def execute_task(self, session_id: str, task: str, **kwargs: object) -> _FakeResult:
            return _FakeResult()

    engine_mod = types.ModuleType("role_execution_engine")
    engine_mod.RoleExecutionEngine = _FakeEngine  # type: ignore[attr-defined]
    monkeypatch.setitem(
        sys.modules,
        "nucleus.Z_Microkernel.orchestrator.role_execution_engine",
        engine_mod,
    )

    msg = {"id": "msg-t2", "source": "test", "summary": "engine task", "phase": "execute"}
    content, elapsed = module._execute_swarm_task("worker_eng", msg)

    assert content == "engine produced this result"
    assert elapsed < 1.0
