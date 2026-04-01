"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Import hygiene coverage for RoleExecutionEngine.
Tags:
  - tests
  - nucleus
  - orchestrator
  - import-hygiene
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""

from __future__ import annotations

from pathlib import Path

from nucleus.Z_Microkernel.orchestrator.role_execution_engine import RoleExecutionEngine

PROJECT_ROOT = Path(__file__).resolve().parents[4]


def test_role_execution_engine_import_smoke() -> None:
    """RoleExecutionEngine remains importable via canonical package path."""
    assert RoleExecutionEngine.__name__ == "RoleExecutionEngine"


def test_role_execution_engine_source_uses_package_imports() -> None:
    """RoleExecutionEngine must not rely on cwd path mutation or bare mesh imports."""
    source = (
        PROJECT_ROOT / "nucleus/Z-Microkernel/orchestrator/role_execution_engine.py"
    ).read_text(encoding="utf-8")

    assert "sys.path.insert" not in source
    assert "from synapse_registry import get_synapse_registry" not in source
    assert "from synapse_router import get_synapse_router" not in source
    assert 'import_module("nucleus.Z_Microkernel.mesh.synapse.registry")' in source
    assert 'import_module("nucleus.Z_Microkernel.mesh.synapse.router")' in source
