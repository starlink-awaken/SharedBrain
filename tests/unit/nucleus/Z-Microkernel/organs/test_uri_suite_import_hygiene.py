from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Import hygiene guardrails for URI and binding strategy tests.
Tags:
  - tests
  - nucleus
  - uri
  - import-hygiene
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Uri Suite Import Hygiene ≡ Test
# 内涵 ≝ {Test, Uri, Suite, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestUriSuiteImportHygiene)}
# 功能 ⊢ {Test_Uri, Uri_Suite, Suite_Init}
# =============================================================================



import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[5]


def _source(name: str) -> str:
    return (PROJECT_ROOT / f"tests/unit/nucleus/Z-Microkernel/organs/{name}").read_text(
        encoding="utf-8"
    )


def test_uri_and_binding_tests_use_canonical_imports() -> None:
    registry_source = _source("test_uri_registry.py")
    parser_source = _source("test_uri_parser.py")
    locking_source = _source("test_uri_locking.py")
    binding_source = _source("test_binding_strategies.py")

    for source in (registry_source, parser_source, locking_source, binding_source):
        assert "sys.path.insert" not in source

    assert "from nucleus.Z_Microkernel.organs.uri import " in registry_source
    assert "from nucleus.Z_Microkernel.organs.uri import " in parser_source

    assert re.search(r"^\s*from execution_coordinator import", locking_source, re.MULTILINE) is None
    assert re.search(r"^\s*from resource_lock import", locking_source, re.MULTILINE) is None
    assert (
        "from organs.D_Execution.organs.execution_coordinator import ExecutionCoordinator"
        in locking_source
    )
    assert (
        "from organs.D_Immunity.organs.resource_lock import ResourceLockRegistry" in locking_source
    )

    assert "except ImportError" not in binding_source
    assert "from organs.D_Execution.organs.mapping.binding_strategies import (" in binding_source
    assert (
        "from organs.D_Execution.organs.mapping.worker_abstraction import WorkerStatus"
        in binding_source
    )
