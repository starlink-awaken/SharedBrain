from __future__ import annotations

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
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Role Execution Engine ≡ Test
# 内涵 ≝ {Test, Role, Execution, Engine}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestRoleExecutionEngine)}
# 功能 ⊢ {Test_Role, Role_Execution, Execution_Init}
# =============================================================================



from pathlib import Path
from typing import Any, cast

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


def test_role_execution_engine_stub_uses_precise_session_types() -> None:
    """Stub should expose concrete session contracts instead of generic dict[Any]."""
    source = (
        PROJECT_ROOT / "nucleus/Z-Microkernel/orchestrator/role_execution_engine.pyi"
    ).read_text(encoding="utf-8")

    assert (
        "def close_session(self, session_id: str) -> SessionCloseSummary | SessionCloseError: ..."
        in source
    )
    assert "def list_sessions(self) -> list[SessionSnapshot]: ..." in source
    assert "def logout(self, session_id: str) -> SessionCloseSummary | SessionCloseError: ..." in source


def test_build_envelope_payload_does_not_mutate_session_context() -> None:
    """Payload key collisions should not mutate stored session context."""
    engine = RoleExecutionEngine()
    session = engine.create_session("developer")
    session.context["priority"] = "high"

    envelope = cast(Any, engine)._build_envelope(  # noqa: SLF001
        session=session,
        task="demo",
        required_capabilities=None,
        payload={"priority": "override"},
        eu_budget=1.0,
    )

    assert session.context["priority"] == "high"
    assert envelope.payload["priority"] == "override"
