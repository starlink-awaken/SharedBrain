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
# Test M10 Governance Committee ≡ Test
# 内涵 ≝ {Test, M10, Governance, Committee}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestM10GovernanceCommittee)}
# 功能 ⊢ {Test_M10, M10_Governance, Governance_Init}
# =============================================================================

"""Unit tests for D-Governance Committee module.

Covers CommitteeFactory, Committee, DeliberationResult, ADRRecord.
"""


from organs.D_Governance.organs.collab_protocol import ADRRecord, CollabProtocolRegistry
from organs.D_Governance.organs.committee import (
    Committee,
    CommitteeFactory,
    DeliberationResult,
)

# ── CommitteeFactory ─────────────────────────────────────────────


class TestCommitteeFactory:
    def test_product_committee_has_roles(self) -> None:
        c = CommitteeFactory.product_committee()
        assert len(c.roles) > 0
        assert c.name

    def test_execution_committee_has_roles(self) -> None:
        c = CommitteeFactory.execution_committee()
        assert len(c.roles) > 0

    def test_advisory_committee_default_domain(self) -> None:
        c = CommitteeFactory.advisory_committee()
        assert "Advisory" in c.name or len(c.roles) > 0

    def test_advisory_committee_custom_domain(self) -> None:
        c = CommitteeFactory.advisory_committee(domain="security")
        assert c is not None

    def test_full_committee(self) -> None:
        c = CommitteeFactory.full_committee()
        assert len(c.roles) >= 3

    def test_for_domain_known(self) -> None:
        c = CommitteeFactory.for_domain("architecture")
        assert c is not None
        assert len(c.roles) > 0

    def test_list_domains_returns_list(self) -> None:
        domains = CommitteeFactory.list_domains()
        assert isinstance(domains, list)
        assert len(domains) > 0

    def test_from_template_product(self) -> None:
        c = CommitteeFactory.from_template("product")
        assert c is not None


# ── Committee ────────────────────────────────────────────────────


class TestCommittee:
    def test_create_standard(self) -> None:
        c = Committee.create_standard("TestProject")
        assert "TestProject" in c.name
        assert len(c.roles) == 5

    def test_standard_has_prime_role(self) -> None:
        c = Committee.create_standard("Proj")
        names = [r.name for r in c.roles]
        assert any("Prime" in n or "prime" in n.lower() for n in names)

    def test_role_names_list(self) -> None:
        c = Committee.create_standard("Proj")
        names = c.role_names()
        assert isinstance(names, list)
        assert len(names) == 5

    def test_decision_makers(self) -> None:
        c = Committee.create_standard("Proj")
        dm = c.decision_makers()
        assert isinstance(dm, list)

    def test_deliberate_returns_result(self) -> None:
        c = Committee.create_standard("Proj")
        result = c.deliberate("Should we use microservices?")
        assert isinstance(result, DeliberationResult)
        assert "microservices" in result.item.question

    def test_deliberate_with_options(self) -> None:
        c = Committee.create_standard("Proj")
        result = c.deliberate("Pick a DB", options=["postgres", "mysql"])
        assert len(result.item.options) == 2

    def test_record_decision(self) -> None:
        c = Committee.create_standard("Proj")
        result = c.deliberate("Use Redis?")
        c.record_decision(result, decision="yes", rationale="fast")
        log = c.get_decision_log()
        assert len(log) == 1
        assert log[0]["decision"] == "yes"
        log = c.get_decision_log()
        assert len(log) == 1
        assert log[0]["decision"] == "yes"

    def test_summary_string(self) -> None:
        c = Committee.create_standard("Proj")
        s = c.summary()
        assert isinstance(s, str)
        assert len(s) > 0


# ── ADRRecord via CollabProtocolRegistry ────────────────────────


class TestADRRecord:
    def test_create_adr(self) -> None:
        reg = CollabProtocolRegistry()
        adr = reg.create_adr("ADR-001", "Use event sourcing")
        assert adr.adr_id == "ADR-001"
        assert adr.title == "Use event sourcing"

    def test_accept_adr(self) -> None:
        adr = ADRRecord(adr_id="ADR-002", title="CQRS pattern")
        adr.accept(rationale="Separation of concerns")
        assert adr.status == "accepted"

    def test_list_adrs(self) -> None:
        reg = CollabProtocolRegistry()
        reg.create_adr("ADR-010", "Title A")
        reg.create_adr("ADR-011", "Title B")
        adrs = reg.list_adrs()
        assert len(adrs) == 2
