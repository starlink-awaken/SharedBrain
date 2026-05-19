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
# Test Mock Provider Wiring ≡ Test
# 内涵 ≝ {Test, Mock, Provider, Wiring}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestMockProviderWiring)}
# 功能 ⊢ {Test_Mock, Mock_Provider, Provider_Init}
# =============================================================================


import importlib
import sys
import types
from typing import Any

MODULE_NAME = "nucleus.Z_Microkernel.infrastructure.bos_daemon.main"


class _FakeOracle:
    def __init__(self) -> None:
        self.register_calls: list[dict[str, Any]] = []

    def register_provider(self, provider_id: str, provider: Any, priority: int = 100) -> None:
        self.register_calls.append(
            {
                "provider_id": provider_id,
                "provider": provider,
                "priority": priority,
            }
        )


class _FakeConfig:
    def __init__(self, **kwargs: Any) -> None:
        self.kwargs = kwargs


class _FakeProvider:
    def health_check(self) -> bool:
        return False


class _FakeFactory:
    def create(self, provider_name: str, config: _FakeConfig) -> _FakeProvider:
        del provider_name, config
        return _FakeProvider()


class _FakeMockProvider:
    pass


def _install_fake_inference_oracle(monkeypatch) -> _FakeOracle:
    oracle = _FakeOracle()
    oracle_module = types.ModuleType("inference_oracle")

    class _InferenceOracle:
        @classmethod
        def get_instance(cls) -> _FakeOracle:
            return oracle

    oracle_module.InferenceOracle = _InferenceOracle
    monkeypatch.setitem(
        sys.modules,
        "nucleus.Z_Microkernel.infrastructure.oracle.inference_oracle",
        oracle_module,
    )
    return oracle


def test_daemon_default_boot_does_not_register_local_mock_provider(monkeypatch) -> None:
    module = importlib.import_module(MODULE_NAME)
    oracle = _install_fake_inference_oracle(monkeypatch)
    monkeypatch.delenv("BOS_ENABLE_LOCAL_MOCK_PROVIDER", raising=False)
    monkeypatch.delenv("BOS_LLM_KEY", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.setattr(
        module,
        "_load_llm_provider_components",
        lambda: (_FakeConfig, _FakeFactory, _FakeMockProvider),
    )

    module.BosDaemon()._init_inference_oracle()

    assert [call["provider_id"] for call in oracle.register_calls] == []


def test_daemon_explicit_opt_in_registers_local_mock_provider(monkeypatch) -> None:
    module = importlib.import_module(MODULE_NAME)
    oracle = _install_fake_inference_oracle(monkeypatch)
    monkeypatch.setenv("BOS_ENABLE_LOCAL_MOCK_PROVIDER", "1")
    monkeypatch.delenv("BOS_LLM_KEY", raising=False)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.setattr(
        module,
        "_load_llm_provider_components",
        lambda: (_FakeConfig, _FakeFactory, _FakeMockProvider),
    )

    module.BosDaemon()._init_inference_oracle()

    assert [call["provider_id"] for call in oracle.register_calls] == ["mock"]
    assert isinstance(oracle.register_calls[0]["provider"], _FakeMockProvider)
    assert oracle.register_calls[0]["priority"] == 200
