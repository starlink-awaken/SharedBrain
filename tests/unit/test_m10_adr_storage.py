from __future__ import annotations

"""
---
Type: Test
Layer: L4
Domain: D-Governance
Status: ACTIVE
Updated: 2026-03-08
Authority: 4
Keywords: [adr, sqlite, governance, unit-test]
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test M10 Adr Storage ≡ Test
# 内涵 ≝ {Test, M10, Adr, Storage}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestM10AdrStorage)}
# 功能 ⊢ {Test_M10, M10_Adr, Adr_Init}
# =============================================================================


# =============================================================================
# tests/unit/test_m10_adr_storage.py
# Unit tests for SQLiteADRStorage — create/list/transition/search
# =============================================================================

import pytest

from organs.D_Governance.organs.adr_storage import (
    ADR_ACCEPTED,
    ADR_DECIDED,
    ADR_DRAFT,
    ADR_REVIEW,
    ADR_SUPERSEDED,
    ADRRecord,
    SQLiteADRStorage,
)

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture()
def storage(tmp_path) -> SQLiteADRStorage:  # type: ignore[type-arg]
    """Return a fresh SQLiteADRStorage backed by a temp database."""
    db = str(tmp_path / "test_adrs.db")
    return SQLiteADRStorage(db_path=db)


# ---------------------------------------------------------------------------
# Create
# ---------------------------------------------------------------------------


class TestCreate:
    def test_create_returns_adr_record(self, storage: SQLiteADRStorage) -> None:
        adr = storage.create(title="Use SQLite", context="We need persistence")
        assert isinstance(adr, ADRRecord)
        assert adr.title == "Use SQLite"
        assert adr.status == ADR_DRAFT
        assert adr.context == "We need persistence"
        assert adr.decision == ""
        assert adr.id.startswith("ADR-")

    def test_create_default_author_is_prime(self, storage: SQLiteADRStorage) -> None:
        adr = storage.create(title="T", context="C")
        assert adr.author == "@Prime"

    def test_create_custom_author(self, storage: SQLiteADRStorage) -> None:
        adr = storage.create(title="T", context="C", author="@Nyx")
        assert adr.author == "@Nyx"

    def test_create_unique_ids(self, storage: SQLiteADRStorage) -> None:
        ids = {storage.create(title=f"ADR {i}", context="ctx").id for i in range(10)}
        assert len(ids) == 10


# ---------------------------------------------------------------------------
# Get
# ---------------------------------------------------------------------------


class TestGet:
    def test_get_existing(self, storage: SQLiteADRStorage) -> None:
        adr = storage.create(title="Fetch me", context="ctx")
        fetched = storage.get(adr.id)
        assert fetched is not None
        assert fetched.id == adr.id

    def test_get_missing_returns_none(self, storage: SQLiteADRStorage) -> None:
        assert storage.get("ADR-NONEXISTENT") is None


# ---------------------------------------------------------------------------
# List
# ---------------------------------------------------------------------------


class TestList:
    def test_list_empty(self, storage: SQLiteADRStorage) -> None:
        assert storage.list() == []

    def test_list_all(self, storage: SQLiteADRStorage) -> None:
        storage.create(title="A", context="ctx")
        storage.create(title="B", context="ctx")
        assert len(storage.list()) == 2

    def test_list_filtered_by_status(self, storage: SQLiteADRStorage) -> None:
        adr1 = storage.create(title="Draft ADR", context="ctx")
        adr2 = storage.create(title="Review ADR", context="ctx")
        storage.transition(adr2.id, ADR_REVIEW)

        drafts = storage.list(status=ADR_DRAFT)
        reviews = storage.list(status=ADR_REVIEW)
        assert len(drafts) == 1
        assert len(reviews) == 1
        assert drafts[0].id == adr1.id


# ---------------------------------------------------------------------------
# Update
# ---------------------------------------------------------------------------


class TestUpdate:
    def test_update_sets_decision_and_consequences(self, storage: SQLiteADRStorage) -> None:
        adr = storage.create(title="T", context="C")
        result = storage.update(adr.id, decision="Use SQLite", consequences="Better perf")
        assert result is True
        updated = storage.get(adr.id)
        assert updated is not None
        assert updated.decision == "Use SQLite"
        assert updated.consequences == "Better perf"

    def test_update_missing_returns_false(self, storage: SQLiteADRStorage) -> None:
        assert storage.update("ADR-GHOST", decision="nope") is False


# ---------------------------------------------------------------------------
# Transition
# ---------------------------------------------------------------------------


class TestTransition:
    def test_draft_to_review(self, storage: SQLiteADRStorage) -> None:
        adr = storage.create(title="T", context="C")
        assert storage.transition(adr.id, ADR_REVIEW) is True
        assert storage.get(adr.id).status == ADR_REVIEW  # type: ignore[union-attr]

    def test_review_to_decided(self, storage: SQLiteADRStorage) -> None:
        adr = storage.create(title="T", context="C")
        storage.transition(adr.id, ADR_REVIEW)
        assert storage.transition(adr.id, ADR_DECIDED) is True
        assert storage.get(adr.id).status == ADR_DECIDED  # type: ignore[union-attr]

    def test_decided_to_superseded(self, storage: SQLiteADRStorage) -> None:
        adr = storage.create(title="T", context="C")
        storage.transition(adr.id, ADR_REVIEW)
        storage.transition(adr.id, ADR_DECIDED)
        assert storage.transition(adr.id, ADR_SUPERSEDED) is True
        assert storage.get(adr.id).status == ADR_SUPERSEDED  # type: ignore[union-attr]

    def test_review_back_to_draft(self, storage: SQLiteADRStorage) -> None:
        adr = storage.create(title="T", context="C")
        storage.transition(adr.id, ADR_REVIEW)
        assert storage.transition(adr.id, ADR_DRAFT) is True
        assert storage.get(adr.id).status == ADR_DRAFT  # type: ignore[union-attr]

    def test_invalid_transition_returns_false(self, storage: SQLiteADRStorage) -> None:
        adr = storage.create(title="T", context="C")
        # DRAFT → DECIDED is not allowed
        assert storage.transition(adr.id, ADR_DECIDED) is False
        assert storage.get(adr.id).status == ADR_DRAFT  # type: ignore[union-attr]

    def test_superseded_has_no_transitions(self, storage: SQLiteADRStorage) -> None:
        adr = storage.create(title="T", context="C")
        storage.transition(adr.id, ADR_REVIEW)
        storage.transition(adr.id, ADR_DECIDED)
        storage.transition(adr.id, ADR_SUPERSEDED)
        assert storage.transition(adr.id, ADR_DRAFT) is False

    def test_unknown_status_returns_false(self, storage: SQLiteADRStorage) -> None:
        adr = storage.create(title="T", context="C")
        assert storage.transition(adr.id, "INVALID_STATUS") is False

    def test_transition_missing_adr_returns_false(self, storage: SQLiteADRStorage) -> None:
        assert storage.transition("ADR-GHOST", ADR_REVIEW) is False

    # ------------------------------------------------------------------
    # ACCEPTED alias + case-insensitive + re-evaluation reverse path
    # ------------------------------------------------------------------

    def test_m_review_to_accepted(self, storage: SQLiteADRStorage) -> None:
        """REVIEW → ACCEPTED succeeds; ACCEPTED is a valid alias for DECIDED."""
        adr = storage.create(title="T", context="C")
        storage.transition(adr.id, ADR_REVIEW)
        assert storage.transition(adr.id, ADR_ACCEPTED) is True
        assert storage.get(adr.id).status == ADR_ACCEPTED  # type: ignore[union-attr]

    def test_m_transition_case_insensitive(self, storage: SQLiteADRStorage) -> None:
        """transition() accepts lowercase / mixed-case status strings."""
        adr = storage.create(title="T", context="C")
        storage.transition(adr.id, ADR_REVIEW)
        assert storage.transition(adr.id, "accepted") is True
        assert storage.get(adr.id).status == ADR_ACCEPTED  # type: ignore[union-attr]

    def test_m_decided_to_review_re_evaluation(self, storage: SQLiteADRStorage) -> None:
        """DECIDED → REVIEW (re-evaluation path) is allowed."""
        adr = storage.create(title="T", context="C")
        storage.transition(adr.id, ADR_REVIEW)
        storage.transition(adr.id, ADR_DECIDED)
        assert storage.transition(adr.id, ADR_REVIEW) is True
        assert storage.get(adr.id).status == ADR_REVIEW  # type: ignore[union-attr]

    def test_m_accepted_to_review_re_evaluation(self, storage: SQLiteADRStorage) -> None:
        """ACCEPTED → REVIEW (re-evaluation path) is allowed, same as DECIDED."""
        adr = storage.create(title="T", context="C")
        storage.transition(adr.id, ADR_REVIEW)
        storage.transition(adr.id, ADR_ACCEPTED)
        assert storage.transition(adr.id, ADR_REVIEW) is True
        assert storage.get(adr.id).status == ADR_REVIEW  # type: ignore[union-attr]

    def test_m_accepted_to_superseded(self, storage: SQLiteADRStorage) -> None:
        """ACCEPTED → SUPERSEDED is allowed."""
        adr = storage.create(title="T", context="C")
        storage.transition(adr.id, ADR_REVIEW)
        storage.transition(adr.id, ADR_ACCEPTED)
        assert storage.transition(adr.id, ADR_SUPERSEDED) is True
        assert storage.get(adr.id).status == ADR_SUPERSEDED  # type: ignore[union-attr]


# ---------------------------------------------------------------------------
# Search
# ---------------------------------------------------------------------------


class TestSearch:
    def test_search_finds_by_title(self, storage: SQLiteADRStorage) -> None:
        storage.create(title="Use PostgreSQL for analytics", context="perf")
        storage.create(title="Use Redis for caching", context="speed")
        results = storage.search("PostgreSQL")
        assert len(results) == 1
        assert "PostgreSQL" in results[0].title

    def test_search_finds_by_context(self, storage: SQLiteADRStorage) -> None:
        storage.create(title="ADR Alpha", context="microservice architecture preferred")
        storage.create(title="ADR Beta", context="monolith is simpler")
        results = storage.search("microservice")
        assert len(results) == 1

    def test_search_no_match_returns_empty(self, storage: SQLiteADRStorage) -> None:
        storage.create(title="Something", context="unrelated")
        assert storage.search("xyzzy_nonexistent") == []

    def test_search_multiple_results(self, storage: SQLiteADRStorage) -> None:
        storage.create(title="Use SQLite A", context="lightweight database")
        storage.create(title="Use SQLite B", context="embedded database")
        results = storage.search("SQLite")
        assert len(results) == 2

    def test_search_finds_in_decision(self, storage: SQLiteADRStorage) -> None:
        adr = storage.create(title="Database choice", context="need fast reads")
        storage.update(adr.id, decision="Adopt DuckDB for analytics workloads")
        results = storage.search("DuckDB")
        assert len(results) == 1


# ---------------------------------------------------------------------------
# ADRRecord.to_dict
# ---------------------------------------------------------------------------


class TestADRRecord:
    def test_to_dict_has_all_fields(self, storage: SQLiteADRStorage) -> None:
        adr = storage.create(title="Test", context="ctx")
        d = adr.to_dict()
        for field in (
            "id",
            "title",
            "status",
            "context",
            "decision",
            "consequences",
            "author",
            "created_at",
            "updated_at",
        ):
            assert field in d
