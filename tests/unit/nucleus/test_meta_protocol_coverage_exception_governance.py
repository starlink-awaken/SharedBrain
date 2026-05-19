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
# Test Meta Protocol Coverage Exception Governance ≡ Test
# 内涵 ≝ {Test, Meta, Protocol, Coverage, Exception, Governance}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestMetaProtocolCoverageExceptionGovernance)}
# 功能 ⊢ {Test_Meta, Meta_Protocol, Protocol_Init}
# =============================================================================

# ---
# domain: nucleus
# layer: test
# status: active
# ---

import builtins

import pytest

import tests.unit.nucleus.test_meta_protocol_coverage as coverage_mod


class ExternalImportRuntimeError(RuntimeError):
    """RuntimeError raised by an external import hook."""


def test_test_basic_test_imports_fn_still_swallows_import_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    original_import = builtins.__import__

    def fake_import(name, globals=None, locals=None, fromlist=(), level=0):
        if name == "nucleus.Z_Microkernel.organs.meta_protocol.test_basic":
            raise ImportError("optional module missing")
        return original_import(name, globals, locals, fromlist, level)

    monkeypatch.setattr(builtins, "__import__", fake_import)

    coverage_mod.TestMetaProtocolImports().test_test_basic_test_imports_fn()


def test_test_basic_test_imports_fn_propagates_external_runtime_error(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    original_import = builtins.__import__

    def fake_import(name, globals=None, locals=None, fromlist=(), level=0):
        if name == "nucleus.Z_Microkernel.organs.meta_protocol.test_basic":
            raise ExternalImportRuntimeError("external import hook boom")
        return original_import(name, globals, locals, fromlist, level)

    monkeypatch.setattr(builtins, "__import__", fake_import)

    with pytest.raises(ExternalImportRuntimeError, match="external import hook boom"):
        coverage_mod.TestMetaProtocolImports().test_test_basic_test_imports_fn()
