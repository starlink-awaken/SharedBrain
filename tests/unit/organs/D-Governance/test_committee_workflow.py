"""
---
Type: TestSuite
Status: ACTIVE
Version: 1.0.0
Authority: TEST-01
Layer: L4
Domain: D-Governance
Keywords: [committee, workflow, workstream, gate-review, retrospective]
Summary: "Unit tests for D-Governance WorkflowEngine and Committee (TEST-01)"
---
"""

from __future__ import annotations

import importlib.util

# =============================================================================
# Unit tests: organs/D_Governance/organs/workflow_engine.py + committee.py
# Target: 20+ tests — WorkflowEngine, Committee, supporting dataclasses
# =============================================================================
import time
from importlib import import_module
from pathlib import Path

import pytest

if __package__ in {None, ""}:
    bootstrap_path = Path(__file__).with_name("bootstrap.py")
    spec = importlib.util.spec_from_file_location(
        "tests_unit_organs_bootstrap",
        bootstrap_path,
    )
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load bootstrap helper from {bootstrap_path}")
    bootstrap_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bootstrap_module)
    ensure_project_root_on_sys_path = bootstrap_module.ensure_project_root_on_sys_path
else:
    ensure_project_root_on_sys_path = import_module(
        f"{__package__}.bootstrap"
    ).ensure_project_root_on_sys_path

ROOT = ensure_project_root_on_sys_path(Path(__file__).resolve().parents[4])

# ---------------------------------------------------------------------------
# Imports — skip gracefully if source is missing
# ---------------------------------------------------------------------------
try:
    from organs.D_Governance.organs.workflow_engine import (
        GateReview,
        WorkflowEngine,
        WorkflowPhase,
        WorkflowStatus,
        WorkstreamSpec,
    )

    _HAS_WORKFLOW = True
except ImportError:
    _HAS_WORKFLOW = False

try:
    from organs.D_Governance.organs.committee import (
        Committee,
        CommitteeCharter,
        CommitteeFactory,
        CommitteeRole,
        DecisionAuthority,
        DeliberationResult,
        RoleType,
        make_execution_committee,
        make_product_committee,
    )

    _HAS_COMMITTEE = True
except ImportError:
    _HAS_COMMITTEE = False

pytestmark = pytest.mark.skipif(
    not (_HAS_WORKFLOW and _HAS_COMMITTEE),
    reason="D_Governance organs not importable",
)


# =============================================================================
# WorkflowStatus enum (TEST-01-WF-01)
# =============================================================================


class TestWorkflowStatus:
    def test_enum_values_exist(self):
        assert WorkflowStatus.PENDING == "pending"
        assert WorkflowStatus.IN_PROGRESS == "in_progress"
        assert WorkflowStatus.DONE == "done"
        assert WorkflowStatus.BLOCKED == "blocked"
        assert WorkflowStatus.FAILED == "failed"

    def test_all_five_values(self):
        values = {s.value for s in WorkflowStatus}
        assert values == {"pending", "in_progress", "done", "blocked", "failed"}


# =============================================================================
# WorkflowPhase enum (TEST-01-WF-02)
# =============================================================================


class TestWorkflowPhase:
    def test_all_six_phases(self):
        phases = list(WorkflowPhase)
        assert len(phases) == 6

    def test_phase_order_matches_engine(self):
        engine = WorkflowEngine(name="order-check")
        assert engine.PHASE_ORDER == [
            WorkflowPhase.OBSERVE,
            WorkflowPhase.THINK,
            WorkflowPhase.PLAN,
            WorkflowPhase.EXECUTE,
            WorkflowPhase.VERIFY,
            WorkflowPhase.LEARN,
        ]


# =============================================================================
# WorkstreamSpec dataclass (TEST-01-WF-03)
# =============================================================================


class TestWorkstreamSpec:
    def test_minimal_construction(self):
        ws = WorkstreamSpec(ws_id="ws-1", title="Auth refactor")
        assert ws.ws_id == "ws-1"
        assert ws.title == "Auth refactor"
        assert ws.owner == ""
        assert ws.status == WorkflowStatus.PENDING

    def test_full_construction(self):
        ws = WorkstreamSpec(
            ws_id="ws-2",
            title="DB migration",
            owner="@Forge",
            description="Migrate SQLite to Postgres",
            tasks=["schema", "migrate", "test"],
        )
        assert ws.owner == "@Forge"
        assert len(ws.tasks) == 3

    def test_start_transitions_status(self):
        ws = WorkstreamSpec(ws_id="ws-3", title="CI")
        assert ws.started_at is None
        ws.start()
        assert ws.status == WorkflowStatus.IN_PROGRESS
        assert ws.started_at is not None

    def test_complete_sets_done_and_commit(self):
        ws = WorkstreamSpec(ws_id="ws-4", title="Deploy")
        ws.start()
        ws.complete(commit="abc123", tests_added=5)
        assert ws.status == WorkflowStatus.DONE
        assert ws.commit == "abc123"
        assert ws.tests_added == 5

    def test_duration_none_before_complete(self):
        ws = WorkstreamSpec(ws_id="ws-5", title="Lint")
        assert ws.duration_s is None

    def test_duration_computed_after_complete(self):
        ws = WorkstreamSpec(ws_id="ws-6", title="Test")
        ws.start()
        time.sleep(0.01)
        ws.complete()
        assert ws.duration_s is not None
        assert ws.duration_s >= 0


# =============================================================================
# GateReview dataclass (TEST-01-WF-04)
# =============================================================================


class TestGateReview:
    def test_construction(self):
        gate = GateReview(phase_name="verify", test_count=50, test_baseline=30)
        assert gate.phase_name == "verify"
        assert gate.tests_added == 20

    def test_check_gate_passes(self):
        gate = GateReview(phase_name="verify", test_count=50, test_baseline=30, ruff_errors=0)
        result = gate.check_gate(min_tests_added=10, max_ruff_errors=0)
        assert result is True
        assert gate.passed is True

    def test_check_gate_fails_insufficient_tests(self):
        gate = GateReview(phase_name="verify", test_count=31, test_baseline=30, ruff_errors=0)
        result = gate.check_gate(min_tests_added=10, max_ruff_errors=0)
        assert result is False

    def test_check_gate_fails_ruff_errors(self):
        gate = GateReview(phase_name="verify", test_count=50, test_baseline=30, ruff_errors=3)
        result = gate.check_gate(min_tests_added=10, max_ruff_errors=0)
        assert result is False


# =============================================================================
# WorkflowEngine (TEST-01-WF-05)
# =============================================================================


class TestWorkflowEngine:
    def test_init_basic(self):
        engine = WorkflowEngine(name="Feature X")
        assert engine.name == "Feature X"
        assert engine.description == ""
        assert isinstance(engine.workflow_id, str)
        assert len(engine.workflow_id) == 8

    def test_init_with_description(self):
        engine = WorkflowEngine(name="Audit", description="Security audit run")
        assert engine.description == "Security audit run"

    def test_phase_context_manager_observe(self):
        engine = WorkflowEngine(name="Observe test")
        with engine.phase(WorkflowPhase.OBSERVE) as ctx:
            ctx.record("req", "add caching")
            assert ctx.phase == WorkflowPhase.OBSERVE

    def test_phase_records_data(self):
        engine = WorkflowEngine(name="Data record")
        with engine.phase(WorkflowPhase.THINK) as ctx:
            ctx.record("options", ["redis", "memcached"])

        phase_ctx = engine.get_phase(WorkflowPhase.THINK)
        assert phase_ctx is not None
        assert phase_ctx.data["options"] == ["redis", "memcached"]

    def test_phase_add_workstream(self):
        engine = WorkflowEngine(name="Plan test")
        with engine.phase(WorkflowPhase.PLAN) as ctx:
            ws = ctx.add_workstream("ws-a", "API layer", owner="@Forge")
            assert ws.ws_id == "ws-a"
            assert ws.owner == "@Forge"

    def test_get_all_workstreams_across_phases(self):
        engine = WorkflowEngine(name="Multi-phase")
        with engine.phase(WorkflowPhase.PLAN) as ctx:
            ctx.add_workstream("ws-a", "Alpha")
            ctx.add_workstream("ws-b", "Beta")
        with engine.phase(WorkflowPhase.EXECUTE) as ctx:
            ctx.add_workstream("ws-c", "Gamma")

        all_ws = engine.get_all_workstreams()
        assert len(all_ws) == 3

    def test_get_workstream_by_id(self):
        engine = WorkflowEngine(name="Lookup test")
        with engine.phase(WorkflowPhase.PLAN) as ctx:
            ctx.add_workstream("ws-target", "Target WS", owner="@Prime")

        found = engine.get_workstream("ws-target")
        assert found is not None
        assert found.owner == "@Prime"

    def test_get_workstream_missing_returns_none(self):
        engine = WorkflowEngine(name="Miss test")
        assert engine.get_workstream("ws-nonexistent") is None

    def test_completed_phases_property(self):
        engine = WorkflowEngine(name="Phases test")
        with engine.phase(WorkflowPhase.OBSERVE):
            pass
        with engine.phase(WorkflowPhase.THINK):
            pass

        phases = engine.completed_phases
        assert WorkflowPhase.OBSERVE in phases
        assert WorkflowPhase.THINK in phases
        assert WorkflowPhase.PLAN not in phases

    def test_get_summary_structure(self):
        engine = WorkflowEngine(name="Summary test")
        with engine.phase(WorkflowPhase.OBSERVE) as ctx:
            ctx.record("x", 1)
        with engine.phase(WorkflowPhase.PLAN) as ctx:
            ctx.add_workstream("ws-a", "A")

        summary = engine.get_summary()
        assert summary["name"] == "Summary test"
        assert "workflow_id" in summary
        assert summary["workstreams"] == 1
        assert "observe" in summary["phases_completed"]
        assert "plan" in summary["phases_completed"]

    def test_total_tests_added(self):
        engine = WorkflowEngine(name="Tests count")
        with engine.phase(WorkflowPhase.EXECUTE) as ctx:
            ws = ctx.add_workstream("ws-a", "A")
        ws.complete(tests_added=12)

        assert engine.total_tests_added == 12

    def test_add_gate_review(self):
        engine = WorkflowEngine(name="Gate test")
        gate = GateReview(phase_name="verify", test_count=30, test_baseline=20)
        gate.check_gate(min_tests_added=5)
        engine.add_gate_review(gate)

        summary = engine.get_summary()
        assert summary["gate_reviews"] == 1

    def test_format_report_returns_string(self):
        engine = WorkflowEngine(name="Report test")
        with engine.phase(WorkflowPhase.OBSERVE):
            pass
        report = engine.format_report()
        assert isinstance(report, str)
        assert "Report test" in report

    def test_no_phases_initially(self):
        engine = WorkflowEngine(name="Empty")
        assert engine.completed_phases == []
        assert engine.get_all_workstreams() == []


# =============================================================================
# CommitteeRole named constructors (TEST-01-CM-01)
# =============================================================================


class TestCommitteeRole:
    def test_prime_constructor(self):
        role = CommitteeRole.prime()
        assert role.name == "@Prime"
        assert role.role_type == RoleType.CTO
        assert role.decision_weight == 1.5
        assert "architecture" in role.veto_domains

    def test_nyx_constructor(self):
        role = CommitteeRole.nyx()
        assert role.name == "@Nyx"
        assert role.role_type == RoleType.CPO

    def test_forge_constructor(self):
        role = CommitteeRole.forge()
        assert role.name == "@Forge"
        assert role.role_type == RoleType.TECH_LEAD

    def test_to_dict_keys(self):
        role = CommitteeRole.guardian()
        d = role.to_dict()
        assert "name" in d
        assert "archetype" in d
        assert "responsibilities" in d
        assert "authority" in d


# =============================================================================
# CommitteeCharter dataclass (TEST-01-CM-02)
# =============================================================================


class TestCommitteeCharter:
    def test_basic_construction(self):
        charter = CommitteeCharter(name="Arch Board", purpose="Review arch", domain="software")
        assert charter.name == "Arch Board"
        assert charter.domain == "software"
        assert charter.roles == []
        assert charter.decision_protocol == "weighted_majority"

    def test_version_default(self):
        charter = CommitteeCharter(name="QA Board", purpose="QA", domain="testing")
        assert charter.version == "1.0"


# =============================================================================
# Committee class (TEST-01-CM-03)
# =============================================================================


class TestCommittee:
    def test_init_with_kwargs(self):
        committee = Committee(
            name="Test Committee",
            purpose="Unit testing",
            domain="testing",
        )
        assert committee.name == "Test Committee"
        assert committee.purpose == "Unit testing"
        assert committee.roles == []

    def test_init_with_charter(self):
        charter = CommitteeCharter(
            name="Charter Committee",
            purpose="Via charter",
            domain="general",
            roles=[CommitteeRole.prime()],
        )
        committee = Committee(charter)
        assert committee.name == "Charter Committee"
        assert len(committee.roles) == 1

    def test_create_standard_five_roles(self):
        committee = Committee.create_standard("SharedBrain")
        assert "SharedBrain Committee" in committee.name
        assert len(committee.roles) == 5

    def test_add_role(self):
        committee = Committee(name="Growing", purpose="test", domain="dev")
        assert len(committee.roles) == 0
        committee.add_role(CommitteeRole.forge())
        assert len(committee.roles) == 1

    def test_get_role_by_type(self):
        committee = Committee.create_standard("FindRole")
        prime = committee.get_role(RoleType.CTO)
        assert prime is not None
        assert prime.name == "@Prime"

    def test_get_role_by_name(self):
        committee = Committee.create_standard("NameLookup")
        nyx = committee.get_role("@Nyx")
        assert nyx is not None
        assert nyx.role_type == RoleType.CPO

    def test_get_role_missing_returns_none(self):
        committee = Committee(name="Empty", purpose="test", domain="dev")
        assert committee.get_role("@Ghost") is None

    def test_role_names(self):
        committee = Committee.create_standard("Names")
        names = committee.role_names()
        assert "@Prime" in names
        assert "@Forge" in names

    def test_deliberate_records_item(self):
        committee = Committee.create_standard("Deliberate")
        result = committee.deliberate("Use async or sync?", context="perf benchmark")
        assert isinstance(result, DeliberationResult)
        assert result.item.question == "Use async or sync?"

    def test_record_decision(self):
        committee = Committee.create_standard("Decision")
        result = committee.deliberate("Redis or Memcached?")
        committee.record_decision(
            result,
            decision="Redis",
            rationale="Persistence support",
            perspectives={"@Prime": "Redis supports pub/sub"},
        )
        assert result.decision == "Redis"
        assert result.rationale == "Persistence support"
        assert "@Prime" in result.perspectives

    def test_get_decision_log(self):
        committee = Committee.create_standard("Log")
        r1 = committee.deliberate("Q1")
        committee.record_decision(r1, "A1", "Reason 1")
        r2 = committee.deliberate("Q2")
        committee.record_decision(r2, "A2", "Reason 2")

        log = committee.get_decision_log()
        assert len(log) == 2
        questions = [entry["question"] for entry in log]
        assert "Q1" in questions
        assert "Q2" in questions

    def test_summary_string(self):
        committee = Committee.create_standard("Summary test")
        s = committee.summary()
        assert "Committee" in s
        assert "Roles" in s

    def test_to_markdown_string(self):
        committee = Committee.create_standard("Markdown")
        md = committee.to_markdown()
        assert md.startswith("#")
        assert "@Prime" in md


# =============================================================================
# DecisionAuthority enum (TEST-01-CM-04)
# =============================================================================


class TestDecisionAuthority:
    def test_all_four_values(self):
        assert DecisionAuthority.UNILATERAL == "unilateral"
        assert DecisionAuthority.CONSENSUS == "consensus"
        assert DecisionAuthority.MAJORITY == "majority"
        assert DecisionAuthority.ADVISORY == "advisory"


# =============================================================================
# CommitteeFactory (TEST-01-CM-05)
# =============================================================================


class TestCommitteeFactory:
    def test_for_domain_software(self):
        committee = CommitteeFactory.for_domain("software_development", goal="Build B-OS")
        assert committee is not None
        assert len(committee.roles) > 0

    def test_for_domain_security(self):
        committee = CommitteeFactory.for_domain("security_review", goal="Audit auth")
        assert committee is not None

    def test_for_domain_ml_ops(self):
        committee = CommitteeFactory.for_domain("ml_ops", goal="Deploy model")
        assert committee is not None
        role_types = {r.role_type for r in committee.roles}
        assert RoleType.DATA_ARCHITECT in role_types

    def test_from_template_product(self):
        committee = CommitteeFactory.from_template("product")
        assert committee is not None
        assert len(committee.roles) > 0

    def test_from_template_execution(self):
        committee = CommitteeFactory.from_template("execution")
        assert committee is not None


# =============================================================================
# Module-level helpers (TEST-01-CM-06)
# =============================================================================


class TestModuleLevelHelpers:
    def test_make_product_committee(self):
        c = make_product_committee()
        assert c.name == "Product Committee"
        assert len(c.roles) == 3

    def test_make_execution_committee(self):
        c = make_execution_committee()
        assert c is not None
        assert len(c.roles) > 0
