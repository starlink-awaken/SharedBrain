from __future__ import annotations

"""
---
Type: Test
Layer: L4
Domain: D-Governance
Status: ACTIVE
Updated: 2026-03-08
Authority: 4
Keywords: [adr, sqlite, governance, integration, lifecycle]
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Adr Governance ≡ Test
# 内涵 ≝ {Test, Adr, Governance}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestAdrGovernance)}
# 功能 ⊢ {Test_Adr, Adr_Governance, Governance_Init}
# =============================================================================


# =============================================================================
# tests/integration/test_adr_governance.py
# Integration tests — full ADR lifecycle: DRAFT → REVIEW → DECIDED
# =============================================================================

import pytest

from organs.D_Governance.organs.adr_storage import (
    ADR_DECIDED,
    ADR_DRAFT,
    ADR_REVIEW,
    ADR_SUPERSEDED,
    SQLiteADRStorage,
)

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture()
def storage(tmp_path) -> SQLiteADRStorage:  # type: ignore[type-arg]
    return SQLiteADRStorage(db_path=str(tmp_path / "integration_adrs.db"))


# ---------------------------------------------------------------------------
# Full lifecycle
# ---------------------------------------------------------------------------


class TestADRLifecycle:
    def test_draft_to_review_to_decided(self, storage: SQLiteADRStorage) -> None:
        """Happy path: DRAFT → REVIEW → DECIDED."""
        adr = storage.create(
            title="Adopt SQLite as primary persistence layer",
            context="We need lightweight embedded persistence without external deps.",
        )
        assert adr.status == ADR_DRAFT

        # Add detail before promoting to review
        storage.update(
            adr.id,
            decision="Use SQLite for all organ-level storage",
            consequences="+ No external DB setup; - limited concurrent writes",
        )

        # Move to review
        assert storage.transition(adr.id, ADR_REVIEW) is True
        adr_review = storage.get(adr.id)
        assert adr_review is not None
        assert adr_review.status == ADR_REVIEW
        assert adr_review.decision == "Use SQLite for all organ-level storage"

        # Decide
        assert storage.transition(adr.id, ADR_DECIDED) is True
        adr_decided = storage.get(adr.id)
        assert adr_decided is not None
        assert adr_decided.status == ADR_DECIDED

    def test_rework_flow_review_back_to_draft(self, storage: SQLiteADRStorage) -> None:
        """Review board sends ADR back for rework."""
        adr = storage.create(title="Ambiguous ADR", context="needs more detail")
        storage.transition(adr.id, ADR_REVIEW)
        # Send back for rework
        assert storage.transition(adr.id, ADR_DRAFT) is True
        assert storage.get(adr.id).status == ADR_DRAFT  # type: ignore[union-attr]

    def test_supersede_old_decision(self, storage: SQLiteADRStorage) -> None:
        """A decided ADR can be superseded by a newer one."""
        old_adr = storage.create(title="Old DB choice", context="legacy context")
        storage.transition(old_adr.id, ADR_REVIEW)
        storage.transition(old_adr.id, ADR_DECIDED)

        # New ADR supersedes the old one
        new_adr = storage.create(title="New DB choice", context="modern requirements")
        storage.transition(new_adr.id, ADR_REVIEW)
        storage.transition(new_adr.id, ADR_DECIDED)

        assert storage.transition(old_adr.id, ADR_SUPERSEDED) is True
        assert storage.get(old_adr.id).status == ADR_SUPERSEDED  # type: ignore[union-attr]

    def test_full_lifecycle_persists_across_instances(self, tmp_path) -> None:  # type: ignore[type-arg]
        """All state transitions survive DB re-instantiation."""
        db = str(tmp_path / "lifecycle_adrs.db")

        s1 = SQLiteADRStorage(db_path=db)
        adr = s1.create(title="Persist Me", context="test context")
        s1.transition(adr.id, ADR_REVIEW)

        s2 = SQLiteADRStorage(db_path=db)
        record = s2.get(adr.id)
        assert record is not None
        assert record.status == ADR_REVIEW

        s2.transition(adr.id, ADR_DECIDED)

        s3 = SQLiteADRStorage(db_path=db)
        final = s3.get(adr.id)
        assert final is not None
        assert final.status == ADR_DECIDED


# ---------------------------------------------------------------------------
# List and filter
# ---------------------------------------------------------------------------


class TestListAndFilter:
    def test_list_by_status_across_multiple_adrs(self, storage: SQLiteADRStorage) -> None:
        a1 = storage.create(title="ADR-1", context="ctx")  # noqa: F841
        a2 = storage.create(title="ADR-2", context="ctx")
        a3 = storage.create(title="ADR-3", context="ctx")

        storage.transition(a2.id, ADR_REVIEW)
        storage.transition(a3.id, ADR_REVIEW)
        storage.transition(a3.id, ADR_DECIDED)

        assert len(storage.list(status=ADR_DRAFT)) == 1
        assert len(storage.list(status=ADR_REVIEW)) == 1
        assert len(storage.list(status=ADR_DECIDED)) == 1
        assert len(storage.list()) == 3


# ---------------------------------------------------------------------------
# Search integration
# ---------------------------------------------------------------------------


class TestSearchIntegration:
    def test_search_across_lifecycle(self, storage: SQLiteADRStorage) -> None:
        adr = storage.create(
            title="Microservice event-driven architecture",
            context="We need decoupled services communicating via events.",
        )
        storage.update(
            adr.id,
            decision="Use Apache Kafka as the event bus",
            consequences="Operational overhead but better scalability",
        )

        results = storage.search("Kafka")
        assert len(results) == 1
        assert results[0].id == adr.id

    def test_search_returns_empty_for_no_match(self, storage: SQLiteADRStorage) -> None:
        storage.create(title="Unrelated ADR", context="nothing interesting here")
        assert storage.search("alien_technology_xyz") == []

    def test_search_multiple_adrs_match(self, storage: SQLiteADRStorage) -> None:
        storage.create(title="Python for scripts", context="lightweight tasks")
        storage.create(title="Python for ETL", context="data pipelines")
        storage.create(title="Go for services", context="high performance")
        results = storage.search("Python")
        assert len(results) == 2
