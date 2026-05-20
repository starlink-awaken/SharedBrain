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
# Test Llm Concrete Providers ≡ Test
# 内涵 ≝ {Test, Llm, Concrete, Providers}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestLlmConcreteProviders)}
# 功能 ⊢ {Test_Llm, Llm_Concrete, Concrete_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: test
# status: active
# version: 1.0.0
# owner: bos-core
# summary: "15+ unit tests for concrete LLM providers: Anthropic, OpenAI, Gemini + factory integration (AGENT-01)"
# authority: organs/D-Execution/AGENTS.md
# created: "2026-01-01"
# ---
"""
Tests for concrete LLM Provider implementations (AGENT-01).

Coverage:
  - AnthropicProvider: is_available() guards (empty key, MOCK_KEY, no SDK)
  - OpenAIProvider: is_available() guards, available_models, provider_name
  - GeminiProvider: is_available() guards, provider_name, available_models
  - LLMProviderFactory: local/cloud/fallback providers registered, priority chain, fallback
  - factory.get_provider() returns correct instances
  - factory.get_best_available() returns Mock when it is the only available fallback
"""


import os
import sys
from pathlib import Path
from unittest.mock import patch

import pytest

from tests.unit.bootstrap import ensure_organs_paths_on_sys_path, ensure_runtime_organs_subpackage
from tests.unit.organs._compat_loader import resolve_local_bootstrap_helper

ensure_project_root_on_sys_path = resolve_local_bootstrap_helper(__file__, __package__)
ensure_project_root_on_sys_path()
ensure_organs_paths_on_sys_path()
ensure_runtime_organs_subpackage("D_Execution")
ensure_runtime_organs_subpackage("D_Harness")

from organs.D_Execution.organs.llm.anthropic_provider import AnthropicProvider
from organs.D_Execution.organs.llm.deepseek_provider import DeepSeekProvider
from organs.D_Execution.organs.llm.gemini_provider import GeminiProvider
from organs.D_Execution.organs.llm.ollama_provider import OllamaProvider
from organs.D_Execution.organs.llm.openai_provider import OpenAIProvider
from organs.D_Execution.organs.llm.provider import MockLLMProvider
from organs.D_Execution.organs.llm.provider_factory import LLMProviderFactory

# ===========================================================================
# Helpers
# ===========================================================================


def _factory_no_env_keys() -> LLMProviderFactory:
    """Return a fresh factory with all real API keys stripped from environment."""
    env_patch = {
        "ANTHROPIC_API_KEY": "",
        "OPENAI_API_KEY": "",
        "GOOGLE_API_KEY": "",
    }
    with patch.dict(os.environ, env_patch, clear=False):
        return LLMProviderFactory()


def _factory_with_only_mock_available() -> LLMProviderFactory:
    """Return a factory in a deterministic fallback-only state."""
    factory = _factory_no_env_keys()
    factory._registry = {"mock": MockLLMProvider()}
    factory._priority = ["mock"]
    return factory


# ===========================================================================
# AnthropicProvider — 5 tests
# ===========================================================================


class TestAnthropicProvider:
    def test_empty_api_key_not_available(self) -> None:
        """AnthropicProvider with empty key must report unavailable."""
        p = AnthropicProvider(api_key="")
        assert p.is_available() is False

    def test_mock_key_not_available(self) -> None:
        """AnthropicProvider with MOCK_KEY sentinel must report unavailable."""
        p = AnthropicProvider(api_key="MOCK_KEY")
        assert p.is_available() is False

    def test_provider_name(self) -> None:
        """provider_name must equal 'anthropic'."""
        p = AnthropicProvider(api_key="")
        assert p.provider_name == "anthropic"

    def test_available_models_contain_claude(self) -> None:
        """available_models must include known Claude model identifiers."""
        p = AnthropicProvider(api_key="")
        models = p.available_models
        assert isinstance(models, list)
        assert len(models) > 0
        assert any("claude" in m for m in models)

    def test_unavailable_when_sdk_missing(self) -> None:
        """AnthropicProvider with a real-looking key but no SDK is unavailable."""
        p = AnthropicProvider(api_key="sk-ant-fake-key-for-test")
        with patch.dict(sys.modules, {"anthropic": None}):
            assert p.is_available() is False


# ===========================================================================
# OpenAIProvider — 5 tests
# ===========================================================================


class TestOpenAIProvider:
    def test_empty_api_key_not_available(self) -> None:
        """OpenAIProvider with empty key must report unavailable."""
        p = OpenAIProvider(api_key="")
        assert p.is_available() is False

    def test_mock_key_not_available(self) -> None:
        """OpenAIProvider with MOCK_KEY sentinel must report unavailable."""
        p = OpenAIProvider(api_key="MOCK_KEY")
        assert p.is_available() is False

    def test_provider_name(self) -> None:
        """provider_name must equal 'openai'."""
        p = OpenAIProvider(api_key="")
        assert p.provider_name == "openai"

    def test_available_models(self) -> None:
        """available_models must include gpt-4o and gpt-3.5-turbo."""
        p = OpenAIProvider(api_key="")
        models = p.available_models
        assert "gpt-4o" in models
        assert "gpt-3.5-turbo" in models

    def test_unavailable_when_sdk_missing(self) -> None:
        """OpenAIProvider with a real-looking key but no SDK is unavailable."""
        p = OpenAIProvider(api_key="sk-fake-key-for-test")
        with patch.dict(sys.modules, {"openai": None}):
            assert p.is_available() is False


# ===========================================================================
# GeminiProvider — 4 tests
# ===========================================================================


class TestGeminiProvider:
    def test_empty_api_key_not_available(self) -> None:
        """GeminiProvider with empty key must report unavailable."""
        p = GeminiProvider(api_key="")
        assert p.is_available() is False

    def test_mock_key_not_available(self) -> None:
        """GeminiProvider with MOCK_KEY sentinel must report unavailable."""
        p = GeminiProvider(api_key="MOCK_KEY")
        assert p.is_available() is False

    def test_provider_name(self) -> None:
        """provider_name must equal 'gemini'."""
        p = GeminiProvider(api_key="")
        assert p.provider_name == "gemini"

    def test_available_models_contain_gemini(self) -> None:
        """available_models must include known Gemini model identifiers."""
        p = GeminiProvider(api_key="")
        models = p.available_models
        assert isinstance(models, list)
        assert len(models) > 0
        assert any("gemini" in m for m in models)

    def test_unavailable_when_sdk_missing(self) -> None:
        """GeminiProvider with a real-looking key but no SDK is unavailable."""
        p = GeminiProvider(api_key="google-fake-key-for-test")
        with patch.dict(sys.modules, {"google.generativeai": None}):
            assert p.is_available() is False


# ===========================================================================
# DeepSeekProvider — 1 test
# ===========================================================================


class TestDeepSeekProvider:
    def test_does_not_reuse_openai_api_key(self) -> None:
        """DeepSeek must not send a different provider's API key to its endpoint."""
        with patch.dict(
            os.environ,
            {"DEEPSEEK_API_KEY": "", "OPENAI_API_KEY": "sk-openai-should-not-leak"},
            clear=False,
        ):
            provider = DeepSeekProvider()

        assert provider._api_key == ""


# ===========================================================================
# OllamaProvider — 2 tests
# ===========================================================================


class TestOllamaProvider:
    def test_is_available_propagates_unexpected_runtime_error(self) -> None:
        """Unexpected client/runtime errors must not be silently hidden."""
        p = OllamaProvider()
        with patch("requests.get", side_effect=RuntimeError("boom")):
            with pytest.raises(RuntimeError, match="boom"):
                p.is_available()

    def test_available_models_propagates_unexpected_list_models_error(self) -> None:
        """available_models should only fall back for known request/parse failures."""
        p = OllamaProvider()
        with patch.object(p, "_list_models", side_effect=RuntimeError("boom")):
            with pytest.raises(RuntimeError, match="boom"):
                _ = p.available_models


# ===========================================================================
# LLMProviderFactory — 7 tests
# ===========================================================================


class TestLLMProviderFactory:
    def test_all_builtin_providers_registered(self) -> None:
        """Factory must register local, cloud, and fallback providers on init."""
        with patch.dict(
            os.environ, {"ANTHROPIC_API_KEY": "", "OPENAI_API_KEY": "", "GOOGLE_API_KEY": ""}
        ):
            factory = LLMProviderFactory()
        all_providers = factory.get_all_providers()
        assert "ollama" in all_providers
        assert "deepseek" in all_providers
        assert "anthropic" in all_providers
        assert "openai" in all_providers
        assert "gemini" in all_providers
        assert "mock" in all_providers
        assert isinstance(all_providers["ollama"], OllamaProvider)
        assert isinstance(all_providers["deepseek"], DeepSeekProvider)

    def test_mock_always_in_available_providers(self) -> None:
        """mock must always appear in get_available_providers() (no key needed)."""
        with patch.dict(
            os.environ, {"ANTHROPIC_API_KEY": "", "OPENAI_API_KEY": "", "GOOGLE_API_KEY": ""}
        ):
            factory = LLMProviderFactory()
        assert "mock" in factory.get_available_providers()

    def test_get_best_available_returns_mock_when_only_fallback_remains(self) -> None:
        """When mock is the only available provider, best_available must return it."""
        factory = _factory_with_only_mock_available()
        best = factory.get_best_available()
        assert isinstance(best, MockLLMProvider)

    def test_get_provider_anthropic_returns_correct_type(self) -> None:
        """get_provider('anthropic') must return an AnthropicProvider instance."""
        with patch.dict(
            os.environ, {"ANTHROPIC_API_KEY": "", "OPENAI_API_KEY": "", "GOOGLE_API_KEY": ""}
        ):
            factory = LLMProviderFactory()
        provider = factory.get_provider("anthropic")
        assert isinstance(provider, AnthropicProvider)

    def test_get_provider_nonexistent_raises_key_error(self) -> None:
        """get_provider() must raise KeyError for an unregistered name."""
        with patch.dict(
            os.environ, {"ANTHROPIC_API_KEY": "", "OPENAI_API_KEY": "", "GOOGLE_API_KEY": ""}
        ):
            factory = LLMProviderFactory()
        with pytest.raises(KeyError):
            factory.get_provider("nonexistent_provider_xyz")

    def test_priority_chain_local_then_cloud_then_mock(self) -> None:
        """Priority list must follow the factory's local→cloud→fallback chain."""
        with patch.dict(
            os.environ, {"ANTHROPIC_API_KEY": "", "OPENAI_API_KEY": "", "GOOGLE_API_KEY": ""}
        ):
            factory = LLMProviderFactory()
        # Inspect internal priority list order
        priority = factory._priority
        # All builtins must be present
        for name in ("ollama", "deepseek", "anthropic", "openai", "gemini", "mock"):
            assert name in priority, f"{name!r} missing from priority list"
        # Relative ordering must be correct
        assert priority.index("ollama") < priority.index("deepseek")
        assert priority.index("deepseek") < priority.index("anthropic")
        assert priority.index("anthropic") < priority.index("openai")
        assert priority.index("openai") < priority.index("gemini")
        assert priority.index("gemini") < priority.index("mock")

    def test_provider_modules_do_not_ship_base_membrane_fallbacks(self) -> None:
        """LLM provider seam must not include BaseMembrane fallback shims."""
        repo_root = Path(__file__).resolve().parents[4]
        targets = [
            repo_root / "organs/D_Execution/organs/llm/anthropic_provider.py",
            repo_root / "organs/D_Execution/organs/llm/openai_provider.py",
            repo_root / "organs/D_Execution/organs/llm/gemini_provider.py",
            repo_root / "organs/D_Execution/organs/llm/provider_factory.py",
        ]
        forbidden = (
            "BaseMembrane = object",
            "class BaseMembrane:",
            "class BaseMembrane(",
            "except (ImportError, ModuleNotFoundError):",
        )

        for path in targets:
            content = path.read_text(encoding="utf-8")
            for needle in forbidden:
                assert needle not in content, f"{path.name} still contains BaseMembrane shim: {needle}"
