"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Engineer"
Layer: tests/unit
Summary: Runtime import fail-fast coverage for D-Genesis archetype writer membrane dependency.
Authority: organs/D-Genesis/AGENTS.md
---
"""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[4]
ARCHETYPE_WRITER_PATH = PROJECT_ROOT / "organs/D_Genesis/organs/archetype_writer.py"


def _exec_module_with_missing_basemembrane(path: Path, module_name: str, monkeypatch) -> None:
    original_import = __import__

    def guarded_import(name, globals=None, locals=None, fromlist=(), level=0):
        if name == "nucleus.Z_Microkernel.organs.base_membrane":
            raise ImportError("BaseMembrane missing for test")
        return original_import(name, globals, locals, fromlist, level)

    monkeypatch.setattr("builtins.__import__", guarded_import)
    spec = importlib.util.spec_from_file_location(module_name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)


def test_archetype_writer_import_fails_fast_without_basemembrane(monkeypatch):
    with pytest.raises(ImportError, match="BaseMembrane missing for test"):
        _exec_module_with_missing_basemembrane(
            ARCHETYPE_WRITER_PATH,
            "tests.runtime.archetype_writer_missing_basemembrane",
            monkeypatch,
        )
