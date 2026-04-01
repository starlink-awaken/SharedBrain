# ---
# domain: nucleus
# layer: test
# status: active
# ---
from __future__ import annotations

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
