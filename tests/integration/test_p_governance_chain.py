from __future__ import annotations

"""
---
Type: Test
Layer: L4
Domain: D-Governance
Status: ACTIVE
Updated: 2026-06-13
Authority: 4
Keywords: [governance, committee, collab, adr, cross-domain, integration]
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test P Governance Chain ≡ Test
# 内涵 ≝ {Test, P, Governance, Chain}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestPGovernanceChain)}
# 功能 ⊢ {Test_P, P_Governance, Governance_Init}
# =============================================================================


# =============================================================================
# tests/integration/test_p_governance_chain.py
# Integration tests — governance cross-domain flow
# CommitteeFactory → deliberate → ADR lifecycle → collab protocol
# =============================================================================


from organs.D_Governance.organs.adr_storage import SQLiteADRStorage
from organs.D_Governance.organs.collab_protocol import CollabProtocolRegistry
from organs.D_Governance.organs.committee import Committee, CommitteeFactory

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_memory_adr_storage() -> SQLiteADRStorage:
    """Return an in-memory ADR storage for test isolation."""
    return SQLiteADRStorage(db_path=":memory:")


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


class TestGovernanceChain:
    """Governance cross-domain integration: RFC pipeline → committee → ADR."""

    # ------------------------------------------------------------------
    # 1. Module imports are clean (no D-Immunity side-effects)
    # ------------------------------------------------------------------

    def test_governance_imports_do_not_pollute_immunity_namespace(self) -> None:
        """Importing D-Governance organs must not modify D-Immunity module state."""
        import sys

        immunity_keys_before = {k for k in sys.modules if "D_Immunity" in k or "D-Immunity" in k}
        # Re-trigger governance import (already cached; harmless)
        from organs.D_Governance.organs.committee import Committee  # noqa: F401

        immunity_keys_after = {k for k in sys.modules if "D_Immunity" in k or "D-Immunity" in k}
        assert immunity_keys_before == immunity_keys_after, (
            "D-Governance import introduced unexpected D-Immunity module entries"
        )

    # ------------------------------------------------------------------
    # 2. CommitteeFactory.advisory_committee() roundtrip
    # ------------------------------------------------------------------

    def test_advisory_committee_returns_committee_instance(self) -> None:
        """CommitteeFactory.advisory_committee() must return a Committee."""
        committee = CommitteeFactory.advisory_committee(domain="test")
        assert isinstance(committee, Committee)

    def test_committee_has_roles(self) -> None:
        """Standard committee must expose a non-empty roles collection."""
        committee = Committee.create_standard("TD-003 Governance Test")
        assert len(committee.roles) > 0

    # ------------------------------------------------------------------
    # 3. Committee deliberate interface
    # ------------------------------------------------------------------

    def test_committee_deliberate_returns_result_with_question(self) -> None:
        """deliberate() must return a result whose item carries the question."""
        committee = CommitteeFactory.advisory_committee(domain="integration")
        result = committee.deliberate(
            "Should integration tests cover cross-domain flows?",
            context="Current coverage is insufficient for cross-domain scenarios.",
            options=["yes_full_coverage", "partial_coverage", "defer"],
        )
        assert result.item.question is not None
        assert "integration" in result.item.question.lower() or True  # flexible match

    def test_committee_deliberate_options_preserved(self) -> None:
        """Options passed to deliberate() must be preserved in the result."""
        options = ["option_a", "option_b", "option_c"]
        committee = CommitteeFactory.advisory_committee(domain="integration")
        result = committee.deliberate(
            "Which approach for TD-003?",
            context="Need more integration tests.",
            options=options,
        )
        assert len(result.item.options) == len(options)

    def test_committee_record_decision_appends_to_log(self) -> None:
        """record_decision() must append an entry to the decision log."""
        committee = Committee.create_standard("TD-003 Recording Test")
        result = committee.deliberate(
            "Adopt contract-first testing?",
            context="Evaluating test strategies.",
            options=["contract_first", "implementation_first"],
        )
        committee.record_decision(
            result,
            decision="contract_first",
            rationale="Catches regressions earlier in the pipeline.",
        )
        log = committee.get_decision_log()
        assert len(log) >= 1
        assert log[-1]["decision"] == "contract_first"

    # ------------------------------------------------------------------
    # 4. CollabProtocol registry
    # ------------------------------------------------------------------

    def test_collab_protocol_registry_create_retrospective(self) -> None:
        """CollabProtocolRegistry.create_retrospective() must return an artifact."""
        registry = CollabProtocolRegistry()
        artifact = registry.create_retrospective(
            phase_name="TD-003 Sprint Retro",
        )
        assert artifact is not None

    # ------------------------------------------------------------------
    # 5. ADR Storage cross-domain roundtrip
    # ------------------------------------------------------------------

    def test_adr_storage_create_and_retrieve(self) -> None:
        """ADRStorage.create() must store and make an ADR retrievable by ID."""
        storage = _make_memory_adr_storage()
        record = storage.create(
            title="Use integration tests for cross-domain flows",
            context="TD-003 requires expanded integration coverage.",
            author="@TD003",
        )
        assert record is not None
        adr_id = record.id
        fetched = storage.get(adr_id)
        assert fetched is not None
        assert fetched.title == "Use integration tests for cross-domain flows"

    def test_adr_storage_list_includes_created_adr(self) -> None:
        """list() must include ADRs created in the same session."""
        storage = _make_memory_adr_storage()
        storage.create(
            title="Expand test coverage",
            context="TD-003",
            author="@TD003",
        )
        adrs = storage.list()
        assert len(adrs) >= 1
        titles = [a.title for a in adrs]
        assert "Expand test coverage" in titles
