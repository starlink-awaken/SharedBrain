# ---
# domain: D-Execution
# layer: test
# status: active
# ---
from __future__ import annotations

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
