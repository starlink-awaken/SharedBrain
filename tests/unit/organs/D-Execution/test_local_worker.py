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
# Test Local Worker ≡ Test
# 内涵 ≝ {Test, Local, Worker}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestLocalWorker)}
# 功能 ⊢ {Test_Local, Local_Worker, Worker_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: organ
# status: active
# ---

import asyncio
import json

import pytest

from tests.unit.bootstrap import ensure_organs_paths_on_sys_path, ensure_runtime_organs_subpackage
from tests.unit.organs._compat_loader import resolve_local_bootstrap_helper

ensure_project_root_on_sys_path = resolve_local_bootstrap_helper(__file__, __package__)
ensure_project_root_on_sys_path()
ensure_organs_paths_on_sys_path()
ensure_runtime_organs_subpackage("D_Execution")
ensure_runtime_organs_subpackage("D_Harness")

from organs.D_Execution.organs.engine.local_worker import (
    LocalWorker,
    LocalWorkerConfig,
)
from organs.D_Execution.organs.engine.task_store import (
    TaskRecord,
    TaskState,
    TaskStore,
)

# -- fixtures ---------------------------------------------------------------


@pytest.fixture()
def store():
    s = TaskStore(db_path=":memory:")
    yield s
    s.close()


@pytest.fixture()
def worker(store):
    cfg = LocalWorkerConfig(
        poll_interval=0.1,
        max_concurrent=4,
        task_timeout=5.0,
    )
    w = LocalWorker(config=cfg)
    w.store = store
    return w


def _submit(store: TaskStore, task_id: str, task_type: str, **payload) -> None:
    """Helper: create a PENDING task with a JSON-encoded intent."""
    payload["type"] = task_type
    store.save(TaskRecord(task_id=task_id, intent=json.dumps(payload)))


async def _drain(worker: LocalWorker) -> None:
    """Wait for all in-flight worker tasks to finish."""
    if worker._tasks:
        await asyncio.gather(*worker._tasks, return_exceptions=True)


# -- echo -------------------------------------------------------------------


@pytest.mark.asyncio
async def test_echo_execution(worker):
    result = await worker._execute_echo("hello world")
    assert result == {"echo": "hello world"}


def test_parse_intent_returns_raw_type_for_non_string_json_type():
    intent, payload = LocalWorker._parse_intent('{"type": 7, "message": "x"}')
    assert intent == 7
    assert payload == {"message": "x"}


def test_parse_intent_falls_back_to_echo_for_invalid_json():
    intent, payload = LocalWorker._parse_intent("not-json")
    assert intent == "echo"
    assert payload == {"message": "not-json"}


@pytest.mark.asyncio
async def test_echo_round_trip(worker, store):
    _submit(store, "echo-1", "echo", message="round-trip")
    await worker._poll_and_execute()
    await _drain(worker)

    rec = store.get("echo-1")
    assert rec is not None
    assert rec.state == TaskState.completed
    assert json.loads(rec.result)["echo"] == "round-trip"


# -- shell ------------------------------------------------------------------


@pytest.mark.asyncio
async def test_shell_execution(worker):
    result = await worker._execute_shell("echo hello", timeout=5.0)
    assert result["stdout"] == "hello"
    assert result["returncode"] == 0


@pytest.mark.asyncio
async def test_shell_round_trip(worker, store):
    _submit(store, "sh-1", "shell", command="echo hi")
    await worker._poll_and_execute()
    await _drain(worker)

    rec = store.get("sh-1")
    assert rec is not None
    assert rec.state == TaskState.completed
    assert json.loads(rec.result)["stdout"] == "hi"


# -- concurrency -----------------------------------------------------------


@pytest.mark.asyncio
async def test_concurrent_execution(worker, store):
    for i in range(4):
        _submit(store, f"c-{i}", "echo", message=f"msg-{i}")

    await worker._poll_and_execute()
    await _drain(worker)

    for i in range(4):
        rec = store.get(f"c-{i}")
        assert rec is not None
        assert rec.state == TaskState.completed


# -- timeout ----------------------------------------------------------------


@pytest.mark.asyncio
async def test_task_timeout(worker, store):
    _submit(store, "to-1", "shell", command="sleep 60", timeout=0.5)
    await worker._poll_and_execute()
    await _drain(worker)

    rec = store.get("to-1")
    assert rec is not None
    assert rec.state == TaskState.retrying
    assert "timed out" in rec.error.lower()


@pytest.mark.asyncio
async def test_python_timeout_enforced(worker):
    with pytest.raises(TimeoutError, match="Python code timed out"):
        await worker._execute_python("result = sum(range(500000000))", timeout=0.01)


@pytest.mark.asyncio
async def test_python_execution_rejects_non_boolean_success(worker, monkeypatch):
    class _FakeProc:
        returncode = 0

        async def communicate(self, _payload: bytes):
            return (
                b'{"success":"false","output":"","result":null,"error":"boom"}',
                b"",
            )

        def kill(self) -> None:
            return None

    async def _fake_create_subprocess_exec(*_args, **_kwargs):
        return _FakeProc()

    monkeypatch.setattr(asyncio, "create_subprocess_exec", _fake_create_subprocess_exec)

    with pytest.raises(RuntimeError, match="field 'success' must be bool"):
        await worker._execute_python("result = 1", timeout=1.0)


# -- lifecycle --------------------------------------------------------------


@pytest.mark.asyncio
async def test_start_stop(worker, store):
    _submit(store, "lf-1", "echo", message="lifecycle")

    await worker.start()
    assert worker._running is True
    await asyncio.sleep(0.3)
    await worker.stop()
    assert worker._running is False

    rec = store.get("lf-1")
    assert rec is not None
    assert rec.state == TaskState.completed


# -- failure ----------------------------------------------------------------


@pytest.mark.asyncio
async def test_failed_task(worker, store):
    _submit(store, "fail-1", "shell", command="false")
    await worker._poll_and_execute()
    await _drain(worker)

    rec = store.get("fail-1")
    assert rec is not None
    assert rec.state == TaskState.retrying
    assert rec.error != ""


@pytest.mark.asyncio
async def test_failed_python_task_surfaces_error(worker, store):
    _submit(store, "py-fail-1", "python", code="raise ValueError('boom')")
    await worker._poll_and_execute()
    await _drain(worker)

    rec = store.get("py-fail-1")
    assert rec is not None
    assert rec.state == TaskState.retrying
    assert "boom" in rec.error


@pytest.mark.asyncio
async def test_execute_llm_raises_when_provider_fails(worker, monkeypatch):
    from organs.D_Execution.organs.llm import provider_factory, quota_router

    class _FailingProvider:
        provider_name = "openai"

        def is_available(self) -> bool:
            return True

        def generate(self, _request):
            raise RuntimeError("provider boom")

    class _Factory:
        def __init__(self, provider):
            self._provider = provider

        def get_provider(self, name: str):
            if name == "openai":
                return self._provider
            raise KeyError(name)

        def get_best_available(self):
            return self._provider

    provider = _FailingProvider()
    monkeypatch.setattr(provider_factory, "get_default_factory", lambda: _Factory(provider))
    monkeypatch.setattr(quota_router, "get_quota_aware_priority", lambda: ["openai"])

    with pytest.raises(RuntimeError, match="provider boom"):
        await worker._execute_llm("hello")


@pytest.mark.asyncio
async def test_failed_llm_task_retries_instead_of_marking_completed(worker, store, monkeypatch):
    from organs.D_Execution.organs.llm import provider_factory, quota_router

    class _FailingProvider:
        provider_name = "openai"

        def is_available(self) -> bool:
            return True

        def generate(self, _request):
            raise RuntimeError("provider boom")

    class _Factory:
        def __init__(self, provider):
            self._provider = provider

        def get_provider(self, name: str):
            if name == "openai":
                return self._provider
            raise KeyError(name)

        def get_best_available(self):
            return self._provider

    provider = _FailingProvider()
    monkeypatch.setattr(provider_factory, "get_default_factory", lambda: _Factory(provider))
    monkeypatch.setattr(quota_router, "get_quota_aware_priority", lambda: ["openai"])

    _submit(store, "llm-fail-1", "llm", prompt="hello")
    await worker._poll_and_execute()
    await _drain(worker)

    rec = store.get("llm-fail-1")
    assert rec is not None
    assert rec.state == TaskState.retrying
    assert "provider boom" in rec.error


@pytest.mark.asyncio
async def test_execute_llm_passes_system_prompt_to_ollama(worker, monkeypatch):
    from organs.D_Execution.organs.llm import provider_factory, quota_router

    class _OllamaProvider:
        provider_name = "ollama"
        default_model = "qwen3.5:4b"
        _base_url = "http://ollama.local"

        def is_available(self) -> bool:
            return True

    class _Factory:
        def __init__(self, provider):
            self._provider = provider

        def get_provider(self, name: str):
            if name == "ollama":
                return self._provider
            raise KeyError(name)

        def get_best_available(self):
            return self._provider

    class _FakeProc:
        async def communicate(self):
            return (
                b'{"response":"ok","model":"qwen3.5:4b","prompt_eval_count":1,"eval_count":2}',
                b"",
            )

    captured: dict[str, object] = {}
    provider = _OllamaProvider()

    async def _fake_create_subprocess_exec(*args, **_kwargs):
        payload_index = args.index("-d") + 1
        captured["payload"] = json.loads(args[payload_index])
        return _FakeProc()

    monkeypatch.setattr(provider_factory, "get_default_factory", lambda: _Factory(provider))
    monkeypatch.setattr(quota_router, "get_quota_aware_priority", lambda: ["ollama"])
    monkeypatch.setattr(asyncio, "create_subprocess_exec", _fake_create_subprocess_exec)

    result = await worker._execute_llm("hello", system="system guidance")

    assert captured["payload"]["system"] == "system guidance"
    assert result["provider"] == "ollama"


@pytest.mark.asyncio
async def test_unknown_task_type(worker, store):
    _submit(store, "unk-1", "unknown_type")
    await worker._poll_and_execute()
    await _drain(worker)

    rec = store.get("unk-1")
    assert rec is not None
    assert rec.state == TaskState.retrying
    assert "unknown task type" in rec.error.lower()
