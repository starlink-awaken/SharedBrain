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
# Test Legacy Llm Provider ≡ Test
# 内涵 ≝ {Test, Legacy, Llm, Provider}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestLegacyLlmProvider)}
# 功能 ⊢ {Test_Legacy, Legacy_Llm, Llm_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: test
# status: active
# ---

import sys
import types

import pytest

from organs.D_Execution.organs import llm_provider as legacy


class _FakeHTTPError(Exception):
    pass


class _FailingAsyncClient:
    def __init__(self, *args, **kwargs) -> None:
        pass

    async def __aenter__(self) -> _FailingAsyncClient:
        return self

    async def __aexit__(self, exc_type, exc, tb) -> bool:
        return False

    async def post(self, *args, **kwargs):
        raise _FakeHTTPError("network down")


class _FailingSyncClient:
    def __init__(self, *args, **kwargs) -> None:
        pass

    def __enter__(self) -> _FailingSyncClient:
        return self

    def __exit__(self, exc_type, exc, tb) -> bool:
        return False

    def get(self, *args, **kwargs):
        raise _FakeHTTPError("health check down")


def _install_fake_httpx(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(
        sys.modules,
        "httpx",
        types.SimpleNamespace(
            AsyncClient=_FailingAsyncClient,
            Client=_FailingSyncClient,
            HTTPError=_FakeHTTPError,
            Limits=lambda **kwargs: None,
        ),
    )


@pytest.mark.asyncio
async def test_longcat_generate_returns_error_response_on_http_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _install_fake_httpx(monkeypatch)
    provider = legacy.LongcatProvider(
        legacy.LLMConfig(provider="longcat", model="demo", api_key="token")
    )

    response = await provider.generate("hello")

    assert response.finish_reason == "error"
    assert response.metadata["error"] == "network down"


def test_ollama_health_check_returns_false_on_http_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _install_fake_httpx(monkeypatch)
    provider = legacy.OllamaProvider(legacy.LLMConfig(provider="ollama", model="demo"))

    assert provider.health_check() is False


def test_factory_falls_back_to_stub_provider_on_known_init_error() -> None:
    class _BrokenProvider:
        def __init__(self, config: legacy.LLMConfig) -> None:
            raise ValueError("bad config")

    factory = legacy.LLMProviderFactory()
    factory._providers["broken"] = _BrokenProvider

    provider = factory.create("broken", legacy.LLMConfig(provider="broken"))

    assert isinstance(provider, legacy._StubProvider)
