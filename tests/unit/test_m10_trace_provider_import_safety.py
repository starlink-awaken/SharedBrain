from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
Summary: Import-safety tests for trace_provider singleton initialization.
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test M10 Trace Provider Import Safety ≡ Test
# 内涵 ≝ {Test, M10, Trace, Provider, Import, Safety}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestM10TraceProviderImportSafety)}
# 功能 ⊢ {Test_M10, M10_Trace, Trace_Init}
# =============================================================================


import importlib
import sys
from pathlib import Path


def test_trace_provider_import_does_not_initialize_sqlite(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setenv("BOS_ROOT", str(tmp_path))
    monkeypatch.setenv("BOS_TRACE_MODE", "sqlite")

    import nucleus.Z_Microkernel.infrastructure.storage.persistence_provider as persistence_provider

    calls: list[str] = []

    def _fake_initialize_db(db_path: str, schema: str) -> None:
        calls.append(db_path)

    monkeypatch.setattr(
        persistence_provider.PersistenceProvider, "initialize_db", _fake_initialize_db
    )

    sys.modules.pop("nucleus.Z_Microkernel.infrastructure.storage.trace_provider", None)
    module = importlib.import_module("nucleus.Z_Microkernel.infrastructure.storage.trace_provider")

    assert calls == []
    assert hasattr(module, "Tracer")
