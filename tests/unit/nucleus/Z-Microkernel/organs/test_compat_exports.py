from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Copilot"
Layer: tests/unit
Summary: Compatibility-export guards for nucleus.Z_Microkernel.organs.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Compat Exports ≡ Test
# 内涵 ≝ {Test, Compat, Exports}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestCompatExports)}
# 功能 ⊢ {Test_Compat, Compat_Exports, Exports_Init}
# =============================================================================



import importlib

import pytest


def test_microkernel_organs_package_import_stays_lazy() -> None:
    import nucleus.Z_Microkernel.organs as mk_organs

    mk_organs = importlib.reload(mk_organs)

    assert mk_organs is not None
    assert "CognitiveGateway" not in mk_organs.__dict__
    assert "NodeRegistry" not in mk_organs.__dict__


def test_worker_exports_package_import_stays_lazy() -> None:
    import nucleus.Z_Microkernel.orchestrator.workers as worker_exports

    worker_exports = importlib.reload(worker_exports)

    assert worker_exports is not None
    assert "CopilotWorker" not in worker_exports.__dict__
    assert "GeminiWorker" not in worker_exports.__dict__


def test_legacy_export_resolves_canonical_symbol() -> None:
    import nucleus.Z_Microkernel.organs as mk_organs
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane as CanonicalBaseMembrane

    mk_organs = importlib.reload(mk_organs)

    assert mk_organs.BaseMembrane is CanonicalBaseMembrane


def test_legacy_export_fails_explicitly_when_target_import_breaks(monkeypatch: pytest.MonkeyPatch) -> None:
    import nucleus.Z_Microkernel.organs as mk_organs

    mk_organs = importlib.reload(mk_organs)
    original_import_module = mk_organs.import_module

    def fake_import_module(module_path: str):
        if module_path == "nucleus.Z_Microkernel.mesh.discovery.node_registry":
            raise ImportError("synthetic registry import failure")
        return original_import_module(module_path)

    monkeypatch.setattr(mk_organs, "import_module", fake_import_module)

    with pytest.raises(ImportError, match="NodeRegistry"):
        _ = mk_organs.NodeRegistry

    assert "NodeRegistry" not in mk_organs.__dict__


def test_worker_export_fails_explicitly_when_target_import_breaks(monkeypatch: pytest.MonkeyPatch) -> None:
    import nucleus.Z_Microkernel.orchestrator.workers as worker_exports

    worker_exports = importlib.reload(worker_exports)
    original_import_module = worker_exports.import_module

    def fake_import_module(module_path: str):
        if module_path == "nucleus.Z_Microkernel.orchestrator.workers.kiro_adapter":
            raise ImportError("synthetic worker import failure")
        return original_import_module(module_path)

    monkeypatch.setattr(worker_exports, "import_module", fake_import_module)

    with pytest.raises(ImportError, match="KiroAdapter"):
        _ = worker_exports.KiroAdapter

    assert "KiroAdapter" not in worker_exports.__dict__
