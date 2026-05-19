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
# Test Memory Crystallization Gate ≡ Test
# 内涵 ≝ {Test, Memory, Crystallization, Gate}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestMemoryCrystallizationGate)}
# 功能 ⊢ {Test_Memory, Memory_Crystallization, Crystallization_Init}
# =============================================================================

# ---
# domain: D-Memory
# layer: unit test
# status: active
# ---

import sys
from pathlib import Path

import pytest

import organs.D_Memory.organs.crystallization_gate as gate_module
from organs.D_Memory.organs.crystallization_gate import CrystallizationGate, KnowledgeUnit
from tests.unit.bootstrap import load_module_from_path


class _OperationalMutator:
    def evolve_archetype(self, **kwargs) -> None:  # noqa: ANN003
        raise RuntimeError("mutator unavailable")


class _BuggyMutator:
    def evolve_archetype(self, **kwargs) -> None:  # noqa: ANN003
        raise KeyError("mutator bug")


class _OperationalAudit:
    def log_operation(self, **kwargs) -> None:  # noqa: ANN003
        raise RuntimeError("audit unavailable")


class _BuggyAudit:
    def log_operation(self, **kwargs) -> None:  # noqa: ANN003
        raise KeyError("audit bug")


class _FakeAuditSeverity:
    INFO = "info"


def _make_knowledge_unit() -> KnowledgeUnit:
    return KnowledgeUnit(
        unit_id="unit-1",
        content="stable pattern",
        source_event="evt-1",
        context={"user_id": "user-1"},
        importance=0.9,
        confidence=0.9,
        repetition_count=3,
    )


def test_crystallize_degrades_operational_mutator_errors() -> None:
    gate = CrystallizationGate(archetype_mutator=_OperationalMutator())

    record = gate.crystallize(_make_knowledge_unit(), "memory_pattern")

    assert record.target_archetype == "memory_pattern"
    assert record.status == "pending"


def test_crystallize_propagates_programming_mutator_errors() -> None:
    gate = CrystallizationGate(archetype_mutator=_BuggyMutator())

    with pytest.raises(KeyError, match="mutator bug"):
        gate.crystallize(_make_knowledge_unit(), "memory_pattern")


def test_crystallize_degrades_operational_audit_errors(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(gate_module, "_get_audit_severity_enum", lambda: _FakeAuditSeverity)
    gate = CrystallizationGate(audit_trail=_OperationalAudit())

    record = gate.crystallize(_make_knowledge_unit(), "memory_pattern")

    assert record.target_archetype == "memory_pattern"
    assert record.status == "pending"


def test_crystallize_propagates_programming_audit_errors(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(gate_module, "_get_audit_severity_enum", lambda: _FakeAuditSeverity)
    gate = CrystallizationGate(audit_trail=_BuggyAudit())

    with pytest.raises(KeyError, match="audit bug"):
        gate.crystallize(_make_knowledge_unit(), "memory_pattern")


def test_import_fails_fast_when_base_membrane_missing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    module_name = "organs.D_Memory.organs.crystallization_gate"
    module_path = (
        Path(__file__).parents[4] / "organs/D_Memory/organs/crystallization_gate.py"
    )
    original_import = __import__

    def _failing_import(name, globals=None, locals=None, fromlist=(), level=0):
        if name == "nucleus.Z_Microkernel.organs.base_membrane":
            raise ImportError("synthetic missing BaseMembrane")
        return original_import(name, globals, locals, fromlist, level)

    monkeypatch.delitem(sys.modules, module_name, raising=False)
    monkeypatch.setattr("builtins.__import__", _failing_import)

    with pytest.raises(RuntimeError, match="CrystallizationGate requires BaseMembrane"):
        load_module_from_path(module_name, module_path)
