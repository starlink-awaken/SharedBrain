# ---
# domain: D-Memory
# layer: unit test
# status: active
# ---
from __future__ import annotations

import pytest

import organs.D_Memory.organs.crystallization_gate as gate_module
from organs.D_Memory.organs.crystallization_gate import CrystallizationGate, KnowledgeUnit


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
