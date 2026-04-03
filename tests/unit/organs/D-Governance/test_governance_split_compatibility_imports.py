# ---
# domain: D-Governance
# layer: test
# status: active
# ---
from __future__ import annotations

import importlib

import pytest


def test_retrospective_package_preserves_governance_legacy_imports() -> None:
    legacy = importlib.import_module("organs.D_Governance.organs.retrospective")
    modern = importlib.import_module("organs.D_Governance.organs.retrospective.retrospective")

    assert legacy.RetrospectiveEngine is modern.RetrospectiveEngine
    assert legacy.RetrospectiveEntry is modern.RetrospectiveEntry

    with pytest.raises(AttributeError):
        _ = legacy._log


def test_uri_registrar_legacy_import_preserves_governance_registration_surface() -> None:
    legacy = importlib.import_module("organs.D_Governance.organs.uri_registrar")
    modern = importlib.import_module("organs.D_Governance.organs.uri.uri_registrar")

    assert legacy.register_governance_routes is modern.register_governance_routes

    with pytest.raises(AttributeError):
        _ = legacy._log
