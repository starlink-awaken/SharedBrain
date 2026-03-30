# ---
# domain: D-Execution
# layer: test
# status: active
# ---
from __future__ import annotations

import importlib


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
