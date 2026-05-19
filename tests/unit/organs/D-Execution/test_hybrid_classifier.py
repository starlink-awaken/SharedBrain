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
# Test Hybrid Classifier ≡ Test
# 内涵 ≝ {Test, Hybrid, Classifier}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestHybridClassifier)}
# 功能 ⊢ {Test_Hybrid, Hybrid_Classifier, Classifier_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: test
# status: active
# ---

import io

import pytest
import yaml

from organs.D_Execution.organs.hybrid_classifier import HybridIntentClassifier


class UnexpectedPromptLoadError(Exception):
    """Unexpected prompt loading failure used to verify propagation."""


def _make_classifier() -> HybridIntentClassifier:
    classifier = HybridIntentClassifier.__new__(HybridIntentClassifier)
    classifier._prompts = {}
    return classifier


def test_load_prompts_uses_defaults_on_yaml_error(monkeypatch: pytest.MonkeyPatch) -> None:
    classifier = _make_classifier()

    monkeypatch.setattr("builtins.open", lambda *args, **kwargs: io.StringIO("ignored"))
    monkeypatch.setattr(yaml, "safe_load", lambda stream: (_ for _ in ()).throw(yaml.YAMLError("bad yaml")))

    classifier._load_prompts()

    assert classifier._prompts == classifier._get_default_prompts()


def test_load_prompts_uses_defaults_on_empty_yaml(monkeypatch: pytest.MonkeyPatch) -> None:
    classifier = _make_classifier()

    monkeypatch.setattr("builtins.open", lambda *args, **kwargs: io.StringIO(""))
    monkeypatch.setattr(yaml, "safe_load", lambda stream: None)

    classifier._load_prompts()

    assert classifier._prompts == classifier._get_default_prompts()


def test_load_prompts_propagates_unexpected_errors(monkeypatch: pytest.MonkeyPatch) -> None:
    classifier = _make_classifier()

    monkeypatch.setattr("builtins.open", lambda *args, **kwargs: io.StringIO("ignored"))
    monkeypatch.setattr(
        yaml,
        "safe_load",
        lambda stream: (_ for _ in ()).throw(UnexpectedPromptLoadError("boom")),
    )

    with pytest.raises(UnexpectedPromptLoadError):
        classifier._load_prompts()
