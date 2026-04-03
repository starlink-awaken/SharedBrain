# ---
# domain: D-Economy
# layer: test
# status: active
# ---
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest


def _assert_module_fails_fast(
    monkeypatch: pytest.MonkeyPatch,
    *,
    module_name: str,
    relative_path: str,
    expected_message: str,
) -> None:
    module_path = Path(__file__).parents[4] / relative_path
    original_import = __import__

    def _failing_import(name, globals=None, locals=None, fromlist=(), level=0):
        if name == "nucleus.Z_Microkernel.organs.base_membrane":
            raise ImportError("synthetic missing BaseMembrane")
        return original_import(name, globals, locals, fromlist, level)

    monkeypatch.delitem(sys.modules, module_name, raising=False)
    monkeypatch.setattr("builtins.__import__", _failing_import)

    spec = importlib.util.spec_from_file_location(module_name, module_path)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)

    with pytest.raises(RuntimeError, match=expected_message):
        spec.loader.exec_module(module)  # type: ignore[union-attr]


def test_eu_visualizer_import_fails_fast_when_base_membrane_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _assert_module_fails_fast(
        monkeypatch,
        module_name="organs.D_Economy.organs.eu_visualizer",
        relative_path="organs/D_Economy/organs/eu_visualizer.py",
        expected_message="EUVisualizer requires BaseMembrane",
    )


def test_metabolism_import_fails_fast_when_base_membrane_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _assert_module_fails_fast(
        monkeypatch,
        module_name="organs.D_Economy.organs.metabolism",
        relative_path="organs/D_Economy/organs/metabolism.py",
        expected_message="MetabolicMonitor requires BaseMembrane",
    )


def test_economy_controller_import_fails_fast_when_base_membrane_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _assert_module_fails_fast(
        monkeypatch,
        module_name="organs.D_Economy.organs.economy_controller",
        relative_path="organs/D_Economy/organs/economy_controller.py",
        expected_message="EconomyController requires BaseMembrane",
    )
