# ---
# domain: D-Execution
# layer: test
# status: active
# ---
from __future__ import annotations

import importlib

import pytest


def test_continuity_split_preserves_execution_legacy_imports() -> None:
    legacy = importlib.import_module("organs.D_Execution.organs.session_store")
    modern = importlib.import_module("organs.D_Continuity.organs.session.session_store")

    assert legacy.SessionStore is modern.SessionStore
    assert legacy.SessionState is modern.SessionState


def test_harness_split_preserves_execution_legacy_imports() -> None:
    legacy = importlib.import_module("organs.D_Execution.organs.harness_controller")
    modern = importlib.import_module("organs.D_Harness.organs.core.harness_controller")

    assert legacy.HarnessController is modern.HarnessController


def test_extension_split_preserves_execution_legacy_imports() -> None:
    legacy = importlib.import_module("organs.D_Execution.organs.extension_interface")
    modern = importlib.import_module("organs.D_Extension.organs.core.extension_interface")

    assert legacy.UnifiedExtension is modern.UnifiedExtension
    assert legacy.ExtensionManifest is modern.ExtensionManifest


def test_harness_split_preserves_legacy_reshaper_compatibility() -> None:
    legacy = importlib.import_module("organs.D_Execution.organs.output_reshaper")
    modern = importlib.import_module("organs.D_Harness.organs.validation.output_reshaper")

    assert legacy._LegacyReshaper is modern._LegacyReshaper


def test_continuity_atomic_state_split_preserves_public_surface_only() -> None:
    legacy = importlib.import_module("organs.D_Execution.organs.atomic_state_manager")
    modern = importlib.import_module("organs.D_Continuity.organs.state.atomic_state_manager")

    assert legacy.AtomicStateManager is modern.AtomicStateManager
    assert legacy.create_atomic_manager is modern.create_atomic_manager

    with pytest.raises(AttributeError):
        _ = legacy._log


@pytest.mark.parametrize(
    ("legacy_module", "modern_module", "public_symbols"),
    [
        (
            "organs.D_Execution.organs.perception_manager",
            "organs.D_Intelligence.organs.perception_manager",
            ("PerceptionManager", "Perception"),
        ),
        (
            "organs.D_Execution.organs.intent_classifier",
            "organs.D_Intelligence.organs.intent_classifier",
            ("ClassificationResult", "ComplexityLevel", "IntentClassifier"),
        ),
        (
            "organs.D_Execution.organs.semantic_matcher",
            "organs.D_Intelligence.organs.semantic_matcher",
            ("RoleMatchResult", "SemanticMatcher"),
        ),
        (
            "organs.D_Execution.organs.engine.reasoning_engine",
            "organs.D_Intelligence.organs.engine.reasoning_engine",
            ("ReasoningStep", "ReasoningChain", "ReasoningEngine"),
        ),
        (
            "organs.D_Execution.organs.engine.inference_engine",
            "organs.D_Intelligence.organs.engine.inference_engine",
            ("Rule", "Fact", "InferenceEngine"),
        ),
        (
            "organs.D_Execution.organs.engine.perception_validation",
            "organs.D_Intelligence.organs.engine.perception_validation",
            ("PerceptionInput", "ValidationResult", "PerceptionValidation"),
        ),
        (
            "organs.D_Execution.organs.engine.hypothesis_pipeline",
            "organs.D_Intelligence.organs.engine.hypothesis_pipeline",
            ("Hypothesis", "HypothesisPipeline"),
        ),
    ],
)
def test_intelligence_split_preserves_execution_legacy_imports(
    legacy_module: str,
    modern_module: str,
    public_symbols: tuple[str, ...],
) -> None:
    legacy = importlib.import_module(legacy_module)
    modern = importlib.import_module(modern_module)

    for symbol in public_symbols:
        assert getattr(legacy, symbol) is getattr(modern, symbol)

    with pytest.raises(AttributeError):
        _ = legacy._log
