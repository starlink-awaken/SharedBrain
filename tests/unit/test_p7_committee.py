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
# Test P7 Committee ≡ Test
# 内涵 ≝ {Test, P7, Committee}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestP7Committee)}
# 功能 ⊢ {Test_P7, P7_Committee, Committee_Init}
# =============================================================================

"""Tests for dynamic committee system (Phase 7 WS-A)."""


from organs.D_Governance.organs.committee import (
    Committee,
    CommitteeFactory,
    CommitteeRole,
    DeliberationResult,
    RoleType,
)

# ---------------------------------------------------------------------------
# TestCommitteeRole
# ---------------------------------------------------------------------------


class TestCommitteeRole:
    def test_prime_role_type(self) -> None:
        role = CommitteeRole.prime()
        assert role.role_type == RoleType.CTO

    def test_prime_name(self) -> None:
        role = CommitteeRole.prime()
        assert role.name == "@Prime"

    def test_prime_decision_weight(self) -> None:
        role = CommitteeRole.prime()
        assert role.decision_weight == 1.5

    def test_prime_veto_domains_include_architecture(self) -> None:
        role = CommitteeRole.prime()
        assert "architecture" in role.veto_domains

    def test_nyx_role_type(self) -> None:
        role = CommitteeRole.nyx()
        assert role.role_type == RoleType.CPO

    def test_nyx_cpo_responsibilities(self) -> None:
        role = CommitteeRole.nyx()
        assert len(role.responsibilities) >= 1

    def test_nyx_decision_weight(self) -> None:
        role = CommitteeRole.nyx()
        assert role.decision_weight == 1.5

    def test_omega_role_type(self) -> None:
        role = CommitteeRole.omega()
        assert role.role_type == RoleType.CGO

    def test_guardian_role_type(self) -> None:
        role = CommitteeRole.guardian()
        assert role.role_type == RoleType.QA_LEAD

    def test_guardian_has_quality_veto(self) -> None:
        role = CommitteeRole.guardian()
        assert "quality_gates" in role.veto_domains

    def test_forge_role_type(self) -> None:
        role = CommitteeRole.forge()
        assert role.role_type == RoleType.TECH_LEAD

    def test_forge_name(self) -> None:
        role = CommitteeRole.forge()
        assert role.name == "@Forge"

    def test_default_metadata_is_empty(self) -> None:
        role = CommitteeRole.prime()
        assert role.metadata == {}


# ---------------------------------------------------------------------------
# TestCommittee
# ---------------------------------------------------------------------------


class TestCommittee:
    def test_create_standard_has_5_roles(self) -> None:
        c = Committee.create_standard("TestProject")
        assert len(c.roles) == 5

    def test_create_standard_name_contains_project(self) -> None:
        c = Committee.create_standard("Phoenix")
        assert "Phoenix" in c.charter.name

    def test_get_role_by_type(self) -> None:
        c = Committee.create_standard("TestProject")
        role = c.get_role(RoleType.CTO)
        assert role is not None
        assert role.role_type == RoleType.CTO

    def test_get_role_not_found_returns_none(self) -> None:
        c = Committee.create_standard("TestProject")
        role = c.get_role(RoleType.SECURITY)
        assert role is None

    def test_add_role(self) -> None:
        c = Committee.create_standard("TestProject")
        initial_count = len(c.roles)
        new_role = CommitteeRole(role_type=RoleType.SECURITY, name="@Shield")
        c.add_role(new_role)
        assert len(c.roles) == initial_count + 1

    def test_deliberate_creates_result(self) -> None:
        c = Committee.create_standard("TestProject")
        result = c.deliberate("Should we use async workers?")
        assert isinstance(result, DeliberationResult)
        assert result.item.question == "Should we use async workers?"

    def test_deliberate_appends_to_log(self) -> None:
        c = Committee.create_standard("TestProject")
        c.deliberate("Q1?")
        c.deliberate("Q2?")
        assert len(c.get_decision_log()) == 2

    def test_deliberate_with_context_and_options(self) -> None:
        c = Committee.create_standard("TestProject")
        result = c.deliberate(
            "Pick DB", context="We need persistence", options=["postgres", "sqlite"]
        )
        assert result.item.context == "We need persistence"
        assert "postgres" in result.item.options

    def test_record_decision(self) -> None:
        c = Committee.create_standard("TestProject")
        result = c.deliberate("Async or sync?")
        c.record_decision(result, decision="async", rationale="Better throughput")
        assert result.decision == "async"
        assert result.rationale == "Better throughput"

    def test_record_decision_with_perspectives(self) -> None:
        c = Committee.create_standard("TestProject")
        result = c.deliberate("Architecture choice?")
        perspectives = {"@Prime": "Use event-driven", "@Nyx": "Keep it simple"}
        c.record_decision(result, "event-driven", "scalability", perspectives=perspectives)
        assert result.perspectives["@Prime"] == "Use event-driven"

    def test_get_decision_log(self) -> None:
        c = Committee.create_standard("TestProject")
        result = c.deliberate("Q?")
        c.record_decision(result, "decided", "because")
        log = c.get_decision_log()
        assert len(log) == 1
        assert log[0]["question"] == "Q?"
        assert log[0]["decision"] == "decided"

    def test_get_decision_log_keys(self) -> None:
        c = Committee.create_standard("TestProject")
        result = c.deliberate("Q?")
        c.record_decision(result, "yes", "reason")
        entry = c.get_decision_log()[0]
        assert {"question", "decision", "rationale", "decided_at"} <= entry.keys()

    def test_summary_contains_name(self) -> None:
        c = Committee.create_standard("AlphaProject")
        s = c.summary()
        assert "AlphaProject" in s

    def test_summary_contains_role_count(self) -> None:
        c = Committee.create_standard("AlphaProject")
        s = c.summary()
        assert "5" in s

    def test_summary_contains_protocol(self) -> None:
        c = Committee.create_standard("AlphaProject")
        s = c.summary()
        assert "weighted_majority" in s

    def test_committee_id_is_set(self) -> None:
        c = Committee.create_standard("TestProject")
        assert len(c._committee_id) == 8

    def test_standard_committee_domain(self) -> None:
        c = Committee.create_standard("TestProject")
        assert c.charter.domain == "software_development"

    def test_custom_purpose(self) -> None:
        c = Committee.create_standard("TestProject", purpose="Launch to Mars")
        assert c.charter.purpose == "Launch to Mars"

    def test_charter_version_default(self) -> None:
        c = Committee.create_standard("TestProject")
        assert c.charter.version == "1.0"


# ---------------------------------------------------------------------------
# TestCommitteeFactory
# ---------------------------------------------------------------------------


class TestCommitteeFactory:
    def test_for_domain_software_dev(self) -> None:
        c = CommitteeFactory.for_domain("software_development")
        assert len(c.roles) == 5
        assert c.charter.domain == "software_development"

    def test_for_domain_ml_ops(self) -> None:
        c = CommitteeFactory.for_domain("ml_ops", goal="Deploy ML pipeline")
        assert c.charter.domain == "ml_ops"
        types = [r.role_type for r in c.roles]
        assert RoleType.DATA_ARCHITECT in types
        assert RoleType.RESEARCHER in types

    def test_for_domain_security(self) -> None:
        c = CommitteeFactory.for_domain("security_review")
        types = [r.role_type for r in c.roles]
        assert RoleType.SECURITY in types
        assert RoleType.DEVIL_ADVOCATE in types

    def test_for_domain_product_discovery(self) -> None:
        c = CommitteeFactory.for_domain("product_discovery")
        types = [r.role_type for r in c.roles]
        assert RoleType.CPO in types
        assert RoleType.SYNTHESIZER in types

    def test_for_domain_architecture_review(self) -> None:
        c = CommitteeFactory.for_domain("architecture_review")
        types = [r.role_type for r in c.roles]
        assert RoleType.PLATFORM in types

    def test_for_domain_ecosystem(self) -> None:
        c = CommitteeFactory.for_domain("ecosystem")
        types = [r.role_type for r in c.roles]
        assert RoleType.CGO in types

    def test_for_domain_unknown_falls_back(self) -> None:
        c = CommitteeFactory.for_domain("totally_unknown_domain")
        # Falls back to software_development preset
        assert len(c.roles) == 5
        types = [r.role_type for r in c.roles]
        assert RoleType.CTO in types

    def test_from_config_dict(self) -> None:
        config = {
            "domain": "ml_ops",
            "goal": "Ship the model",
            "roles": ["cto", "data_architect", "qa_lead"],
        }
        c = CommitteeFactory.from_config(config)
        assert c.charter.domain == "ml_ops"
        assert c.charter.purpose == "Ship the model"
        assert len(c.roles) == 3

    def test_from_config_default_roles(self) -> None:
        config: dict = {}
        c = CommitteeFactory.from_config(config)
        # Should use default roles: cto, cpo, qa_lead, tech_lead
        assert len(c.roles) == 4

    def test_list_domains_non_empty(self) -> None:
        domains = CommitteeFactory.list_domains()
        assert len(domains) >= 6

    def test_list_domains_contains_software_dev(self) -> None:
        assert "software_development" in CommitteeFactory.list_domains()

    def test_custom_roles(self) -> None:
        c = CommitteeFactory.for_domain(
            "software_development",
            custom_roles=[RoleType.CTO, RoleType.SECURITY],
        )
        assert len(c.roles) == 2
        types = [r.role_type for r in c.roles]
        assert RoleType.SECURITY in types

    def test_domain_expert_role_created(self) -> None:
        c = CommitteeFactory.for_domain("product_discovery")
        types = [r.role_type for r in c.roles]
        assert RoleType.DOMAIN_EXPERT in types
        expert = next(r for r in c.roles if r.role_type == RoleType.DOMAIN_EXPERT)
        assert expert.name == "@Expert"

    def test_devil_advocate_role(self) -> None:
        c = CommitteeFactory.for_domain("security_review")
        types = [r.role_type for r in c.roles]
        assert RoleType.DEVIL_ADVOCATE in types
        da = next(r for r in c.roles if r.role_type == RoleType.DEVIL_ADVOCATE)
        assert da.name == "@Challenger"

    def test_security_role_has_veto_domains(self) -> None:
        c = CommitteeFactory.for_domain("security_review")
        shield = next(r for r in c.roles if r.role_type == RoleType.SECURITY)
        assert "security" in shield.veto_domains

    def test_platform_role_name(self) -> None:
        c = CommitteeFactory.for_domain("architecture_review")
        infra = next(r for r in c.roles if r.role_type == RoleType.PLATFORM)
        assert infra.name == "@Infra"

    def test_all_standard_roles_have_names(self) -> None:
        c = Committee.create_standard("Check")
        for role in c.roles:
            assert role.name.startswith("@"), f"{role.name} doesn't start with @"

    def test_factory_goal_set_in_charter(self) -> None:
        c = CommitteeFactory.for_domain("ml_ops", goal="Train and deploy BERT")
        assert c.charter.purpose == "Train and deploy BERT"

    def test_data_architect_responsibilities(self) -> None:
        c = CommitteeFactory.for_domain("ml_ops")
        schema = next(r for r in c.roles if r.role_type == RoleType.DATA_ARCHITECT)
        assert len(schema.responsibilities) >= 1

    def test_synthesizer_role_in_product_discovery(self) -> None:
        c = CommitteeFactory.for_domain("product_discovery")
        synth = next(r for r in c.roles if r.role_type == RoleType.SYNTHESIZER)
        assert synth.name == "@Bridge"
