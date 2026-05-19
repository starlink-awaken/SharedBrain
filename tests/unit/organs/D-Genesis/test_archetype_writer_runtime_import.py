from __future__ import annotations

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
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Archetype Writer Runtime Import ≡ Test
# 内涵 ≝ {Test, Archetype, Writer, Runtime, Import}
# 外延 ≝ {e | e ∈ D-Genesis ∧ implements(e, TestArchetypeWriterRuntimeImport)}
# 功能 ⊢ {Test_Archetype, Archetype_Writer, Writer_Init}
# =============================================================================



from pathlib import Path

import pytest

from tests.unit.bootstrap import load_module_from_path

PROJECT_ROOT = Path(__file__).resolve().parents[4]
ARCHETYPE_WRITER_PATH = PROJECT_ROOT / "organs/D_Genesis/organs/archetype_writer.py"


def _exec_module_with_missing_basemembrane(path: Path, module_name: str, monkeypatch) -> None:
    original_import = __import__

    def guarded_import(name, globals=None, locals=None, fromlist=(), level=0):
        if name == "nucleus.Z_Microkernel.organs.base_membrane":
            raise ImportError("BaseMembrane missing for test")
        return original_import(name, globals, locals, fromlist, level)

    monkeypatch.setattr("builtins.__import__", guarded_import)
    load_module_from_path(module_name, path)


def test_archetype_writer_import_fails_fast_without_basemembrane(monkeypatch):
    with pytest.raises(ImportError, match="BaseMembrane missing for test"):
        _exec_module_with_missing_basemembrane(
            ARCHETYPE_WRITER_PATH,
            "tests.runtime.archetype_writer_missing_basemembrane",
            monkeypatch,
        )
