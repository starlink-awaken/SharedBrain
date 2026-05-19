from __future__ import annotations

import importlib
import types
from pathlib import Path

import pytest

from nucleus.Z_Microkernel.organs.meta_protocol.service import MetaProtocolService
from organs.D_Execution.organs.engine.dispatch.handlers.memory import MemoryCallHandler
from organs.D_Memory.organs import unified_memory_api as memory_module
from organs.D_Memory.organs.main_controller import MemoryController


class _FakeMemoryAPI:
    async def call(self, action: str, params: dict[str, object]) -> dict[str, object]:
        return {"status": "expected", "action": action, "params": params}


class _WrongMemoryAPI:
    async def call(self, action: str, params: dict[str, object]) -> dict[str, object]:
        return {"status": "wrong", "action": action, "params": params}


def test_public_default_factory_wrappers_delegate_to_defaults_module(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    defaults_module = importlib.import_module("organs.D_Memory.organs.unified_memory_api_defaults")
    fake_built = object()
    fake_default = object()
    reset_calls: list[str] = []

    monkeypatch.setattr(
        defaults_module, "build_default_unified_memory_api", lambda: fake_built, raising=False
    )
    monkeypatch.setattr(
        defaults_module, "get_default_unified_memory_api", lambda: fake_default, raising=False
    )
    monkeypatch.setattr(
        defaults_module,
        "reset_default_unified_memory_api",
        lambda: reset_calls.append("reset"),
        raising=False,
    )

    assert memory_module.build_default_unified_memory_api() is fake_built
    assert memory_module.get_default_unified_memory_api() is fake_default
    memory_module.reset_default_unified_memory_api()
    assert reset_calls == ["reset"]


def test_build_default_unified_memory_api_wires_default_subsystems(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    defaults_module = importlib.import_module("organs.D_Memory.organs.unified_memory_api_defaults")
    fake_holo = object()
    fake_fact = object()
    fake_nks = object()

    monkeypatch.setattr(
        defaults_module, "_build_default_holo_memory", lambda: fake_holo, raising=False
    )
    monkeypatch.setattr(
        defaults_module, "_build_default_fact_graph", lambda: fake_fact, raising=False
    )
    monkeypatch.setattr(
        defaults_module, "_build_default_nks_query_engine", lambda: fake_nks, raising=False
    )

    api = memory_module.build_default_unified_memory_api()

    assert api.health_check() == {
        "status": "healthy",
        "holo_available": True,
        "factgraph_available": True,
        "nks_available": True,
    }


def test_configured_query_subsystems_keep_explicit_canonical_order() -> None:
    api = memory_module.UnifiedMemoryAPI(
        holo_memory=object(),
        fact_graph=object(),
        nks_query_engine=object(),
    )

    configured = api._configured_query_subsystems(["nks", "holo"])  # noqa: SLF001

    assert [name for name, _runner in configured] == ["holo", "nks"]


def test_build_default_unified_memory_api_marks_missing_subsystem_degraded(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    defaults_module = importlib.import_module("organs.D_Memory.organs.unified_memory_api_defaults")
    fake_fact = object()
    fake_nks = object()

    def _boom() -> object:
        raise RuntimeError("holo unavailable")

    monkeypatch.setattr(defaults_module, "_build_default_holo_memory", _boom, raising=False)
    monkeypatch.setattr(
        defaults_module, "_build_default_fact_graph", lambda: fake_fact, raising=False
    )
    monkeypatch.setattr(
        defaults_module, "_build_default_nks_query_engine", lambda: fake_nks, raising=False
    )

    api = memory_module.build_default_unified_memory_api()

    assert api.health_check() == {
        "status": "degraded",
        "holo_available": False,
        "factgraph_available": True,
        "nks_available": True,
    }


def test_build_default_unified_memory_api_keeps_degraded_status_when_holo_health_is_healthy(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    defaults_module = importlib.import_module("organs.D_Memory.organs.unified_memory_api_defaults")

    class _FakeHolo:
        def health_check(self) -> dict[str, object]:
            return {"status": "healthy", "wm_size": 7}

    fake_holo = _FakeHolo()
    fake_nks = object()

    monkeypatch.setattr(
        defaults_module, "_build_default_holo_memory", lambda: fake_holo, raising=False
    )
    monkeypatch.setattr(
        defaults_module, "_build_default_fact_graph", lambda: None, raising=False
    )
    monkeypatch.setattr(
        defaults_module, "_build_default_nks_query_engine", lambda: fake_nks, raising=False
    )

    api = memory_module.build_default_unified_memory_api()

    assert api.health_check() == {
        "status": "degraded",
        "holo_available": True,
        "factgraph_available": False,
        "nks_available": True,
        "wm_size": 7,
    }


def test_default_unified_memory_api_is_cached_and_resettable(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    defaults_module = importlib.import_module("organs.D_Memory.organs.unified_memory_api_defaults")
    builds: list[object] = []

    def _fake_builder() -> object:
        built = object()
        builds.append(built)
        return built

    monkeypatch.setattr(
        defaults_module, "build_default_unified_memory_api", _fake_builder, raising=False
    )

    memory_module.reset_default_unified_memory_api()
    first = memory_module.get_default_unified_memory_api()
    second = memory_module.get_default_unified_memory_api()
    memory_module.reset_default_unified_memory_api()
    third = memory_module.get_default_unified_memory_api()

    assert first is second
    assert third is not first
    assert len(builds) == 2


def test_query_sync_runs_timeout_wrapped_query_contract(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    captured: dict[str, object] = {}
    expected = memory_module.QueryResult(items=[], sources=[], total=0, elapsed_ms=0.0)

    async def _fake_query(
        q: str,
        memory_types: list[str] | None = None,
        limit: int = memory_module.UnifiedMemoryAPI.DEFAULT_LIMIT,
    ) -> memory_module.QueryResult:
        captured["query_args"] = (q, memory_types, limit)
        return expected

    def _fake_run_sync(awaitable: object) -> memory_module.QueryResult:
        import asyncio

        captured["awaitable_type"] = type(awaitable).__name__
        return asyncio.run(awaitable)

    api = memory_module.UnifiedMemoryAPI(holo_memory=None)
    monkeypatch.setattr(api, "query", _fake_query)
    monkeypatch.setattr(memory_module, "run_sync", _fake_run_sync)

    result = api.query_sync("memory", memory_types=["holo"], limit=3, timeout=0.5)

    assert result is expected
    assert captured["query_args"] == ("memory", ["holo"], 3)
    assert captured["awaitable_type"] == "coroutine"


def test_memory_controller_get_api_uses_default_unified_memory_api(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    fake_api = _FakeMemoryAPI()
    monkeypatch.setattr(
        memory_module, "get_default_unified_memory_api", lambda: fake_api, raising=False
    )

    controller = MemoryController()

    assert controller._get_api() is fake_api  # noqa: SLF001


@pytest.mark.asyncio
async def test_memory_call_handler_fallback_uses_default_unified_memory_api(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    fake_api = _FakeMemoryAPI()
    memory_stub = types.SimpleNamespace(
        UnifiedMemoryAPI=lambda: _WrongMemoryAPI(),
        get_default_unified_memory_api=lambda: fake_api,
    )
    original_import = __import__

    def _fake_import(
        name: str,
        globals: dict[str, object] | None = None,
        locals: dict[str, object] | None = None,
        fromlist: tuple[str, ...] = (),
        level: int = 0,
    ) -> object:
        if name == "organs.D_Memory.organs.unified_memory_api":
            return memory_stub
        if name == "organs.D_Memory.organs.main_controller":
            raise ImportError("synthetic missing controller")
        return original_import(name, globals, locals, fromlist, level)

    monkeypatch.setattr("builtins.__import__", _fake_import)

    handler = MemoryCallHandler()
    result = await handler.handle("query", "", {"q": "memory"})

    assert result["status"] == "expected"


def test_meta_protocol_service_memory_uses_default_unified_memory_api(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    fake_api = object()
    memory_stub = types.SimpleNamespace(
        UnifiedMemoryAPI=lambda: object(),
        get_default_unified_memory_api=lambda: fake_api,
    )
    original_import_module = importlib.import_module

    def _fake_import_module(name: str, package: str | None = None) -> object:
        if name == "organs.D_Memory.organs.unified_memory_api":
            return memory_stub
        return original_import_module(name, package)

    monkeypatch.setattr(importlib, "import_module", _fake_import_module)

    service = object.__new__(MetaProtocolService)
    service._memory = None

    assert service.memory is fake_api


def test_memory_docs_reference_default_factory_and_query_sync_contract() -> None:
    readme = Path("organs/D_Memory/README.md").read_text(encoding="utf-8")
    api_reference = Path("docs/02-developers/03-api/67-memory-api-reference.md").read_text(
        encoding="utf-8"
    )

    for content in (readme, api_reference):
        assert "get_default_unified_memory_api" in content
        assert "query_sync(" in content

    assert "build_default_unified_memory_api" in api_reference
    assert "reset_default_unified_memory_api" in api_reference
