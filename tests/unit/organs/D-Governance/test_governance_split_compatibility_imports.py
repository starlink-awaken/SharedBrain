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
# Test Governance Split Compatibility Imports ≡ Test
# 内涵 ≝ {Test, Governance, Split, Compatibility, Imports}
# 外延 ≝ {e | e ∈ D-Governance ∧ implements(e, TestGovernanceSplitCompatibilityImports)}
# 功能 ⊢ {Test_Governance, Governance_Split, Split_Init}
# =============================================================================

# ---
# domain: D-Governance
# layer: test
# status: active
# ---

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
