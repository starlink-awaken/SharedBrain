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
# Test Decision Journal ≡ Test
# 内涵 ≝ {Test, Decision, Journal}
# 外延 ≝ {e | e ∈ D-Governance ∧ implements(e, TestDecisionJournal)}
# 功能 ⊢ {Test_Decision, Decision_Journal, Journal_Init}
# =============================================================================

# ---
# domain: D-Governance
# layer: test
# status: active
# ---

import pytest

from organs.D_Governance.organs.decision_journal import (
    DecisionJournal,
)


@pytest.fixture
def journal() -> DecisionJournal:
    return DecisionJournal()


def test_record_decision(journal: DecisionJournal) -> None:
    entry = journal.record_decision(
        title="Use PostgreSQL",
        context="Need a relational DB",
        decision="PostgreSQL",
        rationale="Better JSON support",
        alternatives=["MySQL", "SQLite"],
        author="alice",
    )
    assert entry.decision_id.startswith("DEC-")
    assert entry.title == "Use PostgreSQL"
    assert entry.alternatives == ["MySQL", "SQLite"]
    assert entry.outcome is None


def test_record_decision_with_tags(journal: DecisionJournal) -> None:
    entry = journal.record_decision(
        title="Use Docker",
        context="Deployment",
        decision="Docker",
        rationale="Portable",
        alternatives=["VM"],
        author="bob",
        tags=["infra", "devops"],
    )
    assert entry.tags == ["infra", "devops"]


def test_get_decision(journal: DecisionJournal) -> None:
    entry = journal.record_decision("X", "ctx", "dec", "rat", [], "alice")
    found = journal.get_decision(entry.decision_id)
    assert found is not None
    assert found.title == "X"


def test_get_decision_not_found(journal: DecisionJournal) -> None:
    assert journal.get_decision("nonexistent") is None


def test_search_by_title(journal: DecisionJournal) -> None:
    journal.record_decision("Use PostgreSQL", "ctx", "dec", "rat", [], "alice")
    journal.record_decision("Use Redis", "ctx", "dec", "rat", [], "alice")
    results = journal.search("PostgreSQL")
    assert len(results) == 1
    assert results[0].title == "Use PostgreSQL"


def test_search_by_tag(journal: DecisionJournal) -> None:
    journal.record_decision("X", "ctx", "dec", "rat", [], "alice", tags=["infra"])
    journal.record_decision("Y", "ctx", "dec", "rat", [], "alice", tags=["security"])
    results = journal.search("infra")
    assert len(results) == 1


def test_search_by_context(journal: DecisionJournal) -> None:
    journal.record_decision("X", "database selection", "dec", "rat", [], "alice")
    results = journal.search("database")
    assert len(results) == 1


def test_record_outcome(journal: DecisionJournal) -> None:
    entry = journal.record_decision("X", "ctx", "dec", "rat", [], "alice")
    journal.record_outcome(entry.decision_id, "Worked great")
    found = journal.get_decision(entry.decision_id)
    assert found.outcome == "Worked great"


def test_record_outcome_not_found(journal: DecisionJournal) -> None:
    with pytest.raises(KeyError):
        journal.record_outcome("nonexistent", "outcome")


def test_list_decisions(journal: DecisionJournal) -> None:
    journal.record_decision("A", "ctx", "dec", "rat", [], "alice", tags=["infra"])
    journal.record_decision("B", "ctx", "dec", "rat", [], "alice", tags=["security"])
    assert len(journal.list_decisions()) == 2
    assert len(journal.list_decisions(tag="infra")) == 1


def test_get_timeline(journal: DecisionJournal) -> None:
    journal.record_decision("First", "ctx", "dec", "rat", [], "alice")
    journal.record_decision("Second", "ctx", "dec", "rat", [], "alice")
    timeline = journal.get_timeline()
    assert len(timeline) == 2
    assert timeline[0].timestamp <= timeline[1].timestamp


def test_export_journal(journal: DecisionJournal) -> None:
    journal.record_decision("X", "ctx", "dec", "rat", ["alt1"], "alice", tags=["t1"])
    exported = journal.export_journal()
    assert len(exported) == 1
    assert exported[0]["title"] == "X"
    assert exported[0]["alternatives"] == ["alt1"]
    assert "decision_id" in exported[0]
