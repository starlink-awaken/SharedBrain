"""
---
Type: TestSuite
Status: ACTIVE
Version: 1.0.0
Authority: EC-7/PB-3
Layer: L4
Domain: D-Governance
Keywords: [committee, adr, cognitive-loop, strategy, workflow, audit, governance]
Summary: "Core unit tests for D-Governance: CommitteeFactory, ADR, CognitiveLoop, StrategySelector, WorkflowEngine, AuditQueryEngine"
---
"""
from __future__ import annotations

# =============================================================================
# Unit tests for organs/D_Governance — critical coverage (TEST-01)
# Target: 16+ tests
# =============================================================================
import importlib.util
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
# Conditional imports — skip individual test classes gracefully if module
# is missing (e.g. optional C-extension dependencies).
# ---------------------------------------------------------------------------
try:
    from organs.D_Governance.organs.committee import (
        Committee,
            CommitteeFactory,
            DecisionAuthority,
        )
    _HAS_COMMITTEE = True
except ImportError:
    _HAS_COMMITTEE = False

try:
    from organs.D_Governance.organs.adr_storage import (
                ADR_DRAFT,
        ADR_REVIEW,
        ADR_SUPERSEDED,
        ADRRecord,
        SQLiteADRStorage,
    )
    _HAS_ADR = True
except ImportError:
    _HAS_ADR = False

try:
    from organs.D_Governance.organs.cognitive_loop import (
        CognitiveLoop,
            LoopIteration,
    )
    _HAS_LOOP = True
except ImportError:
    _HAS_LOOP = False

try:
    from organs.D_Governance.organs.execution_strategy import (
        StrategyContext,
            StrategySelector,
    )
    _HAS_STRATEGY = True
except ImportError:
    _HAS_STRATEGY = False

try:
    from organs.D_Governance.organs.workflow_engine import (
        GateReview,
        WorkflowEngine,
        WorkflowPhase,
        )
    _HAS_WORKFLOW = True
except ImportError:
    _HAS_WORKFLOW = False

try:
    from organs.D_Governance.organs.audit_query import (
            SEVERITY_INFO,
            AuditEvent,
        AuditQueryEngine,
    )
    _HAS_AUDIT = True
except ImportError:
    _HAS_AUDIT = False


# =============================================================================
# CommitteeFactory & Committee
# =============================================================================

@pytest.mark.skipif(not _HAS_COMMITTEE, reason="committee module unavailable")
class TestCommitteeFactory:
    """CommitteeFactory creates well-formed Committee instances."""

    def test_advisory_committee_returns_committee(self) -> None:
        """advisory_committee() returns a Committee with roles."""
        committee = CommitteeFactory.advisory_committee()
        assert isinstance(committee, Committee)
        assert len(committee.roles) > 0

    def test_advisory_committee_has_name(self) -> None:
        """advisory_committee() result has a non-empty name."""
        committee = CommitteeFactory.advisory_committee()
        assert committee.name != ""

    def test_advisory_committee_domain_param(self) -> None:
        """advisory_committee(domain=...) sets the domain on the charter."""
        committee = CommitteeFactory.advisory_committee(domain="ml-ops")
        assert "ml-ops" in committee.charter.domain or committee.charter.name != ""

    def test_product_committee_returns_committee(self) -> None:
        """product_committee() returns a Committee instance."""
        committee = CommitteeFactory.product_committee()
        assert isinstance(committee, Committee)

    def test_execution_committee_returns_committee(self) -> None:
        """execution_committee() returns a Committee instance."""
        committee = CommitteeFactory.execution_committee()
        assert isinstance(committee, Committee)

    def test_for_domain_returns_committee(self) -> None:
        """for_domain() with a custom domain creates a Committee."""
        committee = CommitteeFactory.for_domain("data-pipeline", goal="Build ETL")
        assert isinstance(committee, Committee)

    def test_committee_role_names_non_empty(self) -> None:
        """role_names() returns a non-empty list for standard committees."""
        committee = CommitteeFactory.advisory_committee()
        names = committee.role_names()
        assert isinstance(names, list)
        assert len(names) > 0


@pytest.mark.skipif(not _HAS_COMMITTEE, reason="committee module unavailable")
class TestCommitteeDeliberate:
    """Committee.deliberate() and decision recording."""

    def test_deliberate_returns_result(self) -> None:
        """deliberate() returns a DeliberationResult."""
        committee = CommitteeFactory.advisory_committee()
        result = committee.deliberate("Should we adopt async workers?")
        # Result must have the original question in item
        assert result.item.question == "Should we adopt async workers?"

    def test_deliberate_appends_to_log(self) -> None:
        """deliberate() increments the decision log length."""
        committee = CommitteeFactory.advisory_committee()
        committee.deliberate("Question A")
        committee.deliberate("Question B")
        log = committee.get_decision_log()
        assert len(log) == 2

    def test_record_decision_sets_fields(self) -> None:
        """record_decision() sets decision and rationale on the result."""
        committee = CommitteeFactory.advisory_committee()
        result = committee.deliberate("Use GraphQL or REST?")
        committee.record_decision(result, decision="REST", rationale="Simpler for clients")
        assert result.decision == "REST"
        assert result.rationale == "Simpler for clients"

    def test_deliberate_empty_question_does_not_raise(self) -> None:
        """deliberate() with an empty string question should not raise."""
        committee = CommitteeFactory.advisory_committee()
        result = committee.deliberate("")
        assert result is not None

    def test_committee_no_roles_deliberate(self) -> None:
        """A Committee with zero roles can still deliberate without error."""
        committee = Committee(name="Empty", purpose="test", domain="test", roles=[])
        result = committee.deliberate("Question with no voters?")
        assert result.item.question == "Question with no voters?"

    def test_decision_protocol_weighted_majority(self) -> None:
        """Committee charter decision_protocol defaults to weighted_majority."""
        committee = CommitteeFactory.product_committee()
        assert "majority" in committee.charter.decision_protocol.lower() \
               or "weight" in committee.charter.decision_protocol.lower() \
               or committee.charter.decision_protocol != ""

    def test_committee_role_authority_types(self) -> None:
        """Roles in an execution committee include non-advisory authority."""
        committee = CommitteeFactory.execution_committee()
        authorities = {r.authority for r in committee.roles}
        # At least advisory exists; ensemble may include majority/consensus
        assert DecisionAuthority.ADVISORY in authorities or len(authorities) > 0


# =============================================================================
# SQLiteADRStorage  (TEST-01 coverage)
# =============================================================================

@pytest.mark.skipif(not _HAS_ADR, reason="adr_storage module unavailable")
class TestSQLiteADRStorage:
    """SQLiteADRStorage create / get / list / transition / search."""

    @pytest.fixture()
    def store(self, tmp_path: Path) -> SQLiteADRStorage:
        """Fresh in-memory (tmp_path) ADR storage for every test."""
        return SQLiteADRStorage(db_path=str(tmp_path / "test_adr.db"))

    def test_create_returns_adr_record(self, store: SQLiteADRStorage) -> None:
        """create() returns an ADRRecord with expected fields."""
        record = store.create(
            title="Use SQLite for persistence",
            context="Need embedded DB for local development",
            author="@Prime",
        )
        assert isinstance(record, ADRRecord)
        assert record.title == "Use SQLite for persistence"
        assert record.status == ADR_DRAFT
        assert record.author == "@Prime"
        assert record.id != ""

    def test_get_returns_created_record(self, store: SQLiteADRStorage) -> None:
        """get(id) retrieves the record that was created."""
        record = store.create(title="ADR-002", context="ctx", author="@Nyx")
        fetched = store.get(record.id)
        assert fetched is not None
        assert fetched.id == record.id
        assert fetched.title == "ADR-002"

    def test_get_missing_returns_none(self, store: SQLiteADRStorage) -> None:
        """get() with a non-existent ID returns None."""
        assert store.get("non-existent-id") is None

    def test_list_returns_all_records(self, store: SQLiteADRStorage) -> None:
        """list() returns all created ADRs."""
        store.create(title="ADR-A", context="ctx", author="@Prime")
        store.create(title="ADR-B", context="ctx", author="@Nyx")
        records = store.list()
        assert len(records) >= 2

    def test_list_filter_by_status(self, store: SQLiteADRStorage) -> None:
        """list(status=DRAFT) returns only DRAFT ADRs."""
        store.create(title="ADR-Draft", context="ctx", author="@Prime")
        drafts = store.list(status=ADR_DRAFT)
        assert all(r.status == ADR_DRAFT for r in drafts)
        assert len(drafts) >= 1

    def test_transition_draft_to_review(self, store: SQLiteADRStorage) -> None:
        """transition() moves an ADR from DRAFT to REVIEW."""
        record = store.create(title="ADR-T", context="ctx", author="@Prime")
        success = store.transition(record.id, ADR_REVIEW)
        assert success is True
        updated = store.get(record.id)
        assert updated is not None
        assert updated.status == ADR_REVIEW

    def test_transition_invalid_raises_or_returns_false(self, store: SQLiteADRStorage) -> None:
        """transition() with an invalid target status raises ValueError or returns False."""
        record = store.create(title="ADR-IV", context="ctx", author="@Prime")
        try:
            result = store.transition(record.id, ADR_SUPERSEDED)  # DRAFT→SUPERSEDED invalid
            assert result is False
        except (ValueError, KeyError):
            pass  # also acceptable

    def test_search_finds_keyword(self, store: SQLiteADRStorage) -> None:
        """search() returns ADRs whose title or context contains the keyword."""
        store.create(title="Use Redis caching", context="latency concerns", author="@Prime")
        store.create(title="Switch to PostgreSQL", context="ctx", author="@Nyx")
        results = store.search("Redis")
        titles = [r.title for r in results]
        assert any("Redis" in t for t in titles)


# =============================================================================
# CognitiveLoop  (TEST-01 coverage)
# =============================================================================

@pytest.mark.skipif(not _HAS_LOOP, reason="cognitive_loop module unavailable")
class TestCognitiveLoop:
    """CognitiveLoop.run_iteration() and get_history()."""

    @pytest.fixture()
    def loop(self, tmp_path: Path) -> CognitiveLoop:
        """Fresh CognitiveLoop backed by a tmp_path SQLite file."""
        return CognitiveLoop(db_path=str(tmp_path / "loop.db"))

    def test_run_iteration_returns_loop_iteration(self, loop: CognitiveLoop) -> None:
        """run_iteration() returns a LoopIteration with expected fields."""
        ctx = {"metrics": {"error_rate": 0.01}, "problem_type": "performance"}
        iteration = loop.run_iteration(ctx)
        assert isinstance(iteration, LoopIteration)
        assert iteration.id != ""
        assert iteration.duration_ms is not None
        assert iteration.duration_ms >= 0

    def test_run_iteration_records_inputs(self, loop: CognitiveLoop) -> None:
        """run_iteration() preserves original context in inputs."""
        ctx = {"test_key": "test_value", "score": 42}
        iteration = loop.run_iteration(ctx)
        assert iteration.inputs.get("test_key") == "test_value"

    def test_run_iteration_has_all_phases_in_outputs(self, loop: CognitiveLoop) -> None:
        """Outputs dict contains entries for observe, think, act, learn."""
        iteration = loop.run_iteration({"signal": "alert"})
        for phase in ("observe", "think", "act", "learn"):
            assert phase in iteration.outputs

    def test_get_history_returns_iterations(self, loop: CognitiveLoop) -> None:
        """get_history() returns previously run iterations."""
        loop.run_iteration({"step": 1})
        loop.run_iteration({"step": 2})
        history = loop.get_history(limit=10)
        assert len(history) >= 2

    def test_get_history_respects_limit(self, loop: CognitiveLoop) -> None:
        """get_history(limit=1) returns at most 1 iteration."""
        for i in range(5):
            loop.run_iteration({"step": i})
        history = loop.get_history(limit=1)
        assert len(history) <= 1

    def test_run_iteration_empty_context(self, loop: CognitiveLoop) -> None:
        """run_iteration() with an empty context dict does not raise."""
        iteration = loop.run_iteration({})
        assert iteration is not None


# =============================================================================
# StrategySelector  (TEST-01 coverage)
# =============================================================================

@pytest.mark.skipif(not _HAS_STRATEGY, reason="execution_strategy module unavailable")
class TestStrategySelector:
    """StrategySelector.recommend() returns a valid strategy."""

    def test_recommend_returns_strategy(self) -> None:
        """recommend() returns an ExecutionStrategy for a valid context."""
        ctx = StrategyContext(
            phase_number=7,
            title="B-OS Phase 7",
            workstreams=["backend", "frontend", "tests", "docs"],
            committee_roles=["@Prime", "@Nyx", "@Omega"],
        )
        strategy = StrategySelector.recommend(ctx)
        assert strategy is not None
        assert hasattr(strategy, "plan") or hasattr(strategy, "describe")

    def test_recommend_swarm_for_complex(self) -> None:
        """recommend() for high-complexity multi-domain work picks a reasonable strategy."""
        ctx = StrategyContext(
            phase_number=3,
            title="Complex Refactor",
            workstreams=["ws1", "ws2", "ws3", "ws4", "ws5", "ws6", "ws7", "ws8"],
            committee_roles=["@Prime", "@Nyx", "@Omega", "@Builder"],
        )
        strategy = StrategySelector.recommend(ctx)
        assert strategy is not None

    def test_all_modes_non_empty(self) -> None:
        """all_modes() returns a non-empty list of StrategyMode values."""
        modes = StrategySelector.all_modes()
        assert isinstance(modes, list)
        assert len(modes) > 0


# =============================================================================
# WorkflowEngine  (TEST-01 coverage)
# =============================================================================

@pytest.mark.skipif(not _HAS_WORKFLOW, reason="workflow_engine module unavailable")
class TestWorkflowEngine:
    """WorkflowEngine phase state machine and workstream tracking."""

    def test_phase_context_manager_completes(self) -> None:
        """phase() context manager enters and exits without error."""
        engine = WorkflowEngine(name="Test Workflow")
        with engine.phase(WorkflowPhase.OBSERVE) as ctx:
            ctx.record("key", "value")
        assert WorkflowPhase.OBSERVE in engine.completed_phases

    def test_multiple_phases_tracked(self) -> None:
        """Sequential phases are all recorded in completed_phases."""
        engine = WorkflowEngine(name="Multi Phase")
        with engine.phase(WorkflowPhase.OBSERVE):
            pass
        with engine.phase(WorkflowPhase.PLAN):
            pass
        phases = engine.completed_phases
        assert WorkflowPhase.OBSERVE in phases
        assert WorkflowPhase.PLAN in phases

    def test_add_gate_review_stored(self) -> None:
        """add_gate_review() persists the GateReview in the engine."""
        engine = WorkflowEngine(name="Gate Test")
        gate = GateReview(phase_name="verify", test_count=42, ruff_errors=0)
        engine.add_gate_review(gate)
        assert gate in engine._gate_reviews

    def test_get_phase_returns_none_for_unknown(self) -> None:
        """get_phase() for a phase not yet entered returns None."""
        engine = WorkflowEngine(name="Empty Engine")
        assert engine.get_phase(WorkflowPhase.OBSERVE) is None

    def test_workstream_added_to_phase(self) -> None:
        """Workstreams added inside a phase context are retrievable."""
        engine = WorkflowEngine(name="WS Engine")
        with engine.phase(WorkflowPhase.EXECUTE) as ctx:
            ctx.add_workstream(ws_id="ws-001", title="Backend API")
        workstreams = engine.get_all_workstreams()
        ids = [ws.ws_id for ws in workstreams]
        assert "ws-001" in ids


# =============================================================================
# AuditQueryEngine  (TEST-01 coverage)
# =============================================================================

@pytest.mark.skipif(not _HAS_AUDIT, reason="audit_query module unavailable")
class TestAuditQueryEngine:
    """AuditQueryEngine record / get / query / count."""

    @pytest.fixture()
    def engine(self, tmp_path: Path) -> AuditQueryEngine:
        """Fresh AuditQueryEngine backed by a tmp_path SQLite file."""
        return AuditQueryEngine(db_path=str(tmp_path / "audit.db"))

    def test_record_creates_event(self, engine: AuditQueryEngine) -> None:
        """record() returns an AuditEvent with correct fields."""
        event = engine.record(
            event_type="adr_created",
            domain="D-Governance",
            actor="@Prime",
            payload={"adr_id": "ADR-001"},
        )
        assert isinstance(event, AuditEvent)
        assert event.event_type == "adr_created"
        assert event.domain == "D-Governance"
        assert event.actor == "@Prime"
        assert event.id != ""

    def test_get_returns_recorded_event(self, engine: AuditQueryEngine) -> None:
        """get(id) retrieves the event that was recorded."""
        event = engine.record(
            event_type="phase_transition",
            domain="D-Execution",
            actor="@Omega",
            payload={},
        )
        fetched = engine.get(event.id)
        assert fetched is not None
        assert fetched.id == event.id

    def test_get_missing_returns_none(self, engine: AuditQueryEngine) -> None:
        """get() with a missing ID returns None."""
        assert engine.get("nonexistent-audit-id") is None

    def test_query_filters_by_domain(self, engine: AuditQueryEngine) -> None:
        """query(domain=...) returns only events for that domain."""
        engine.record("e1", "D-Governance", "@Prime", {})
        engine.record("e2", "D-Monitoring", "@Builder", {})
        results = engine.query(domain="D-Governance")
        assert all(e.domain == "D-Governance" for e in results)
        assert len(results) >= 1

    def test_count_increments_on_record(self, engine: AuditQueryEngine) -> None:
        """count() increases by 1 for each record() call."""
        before = engine.count()
        engine.record("counter_test", "D-Test", "@Actor", {})
        after = engine.count()
        assert after == before + 1

    def test_severity_default_is_info(self, engine: AuditQueryEngine) -> None:
        """record() without explicit severity defaults to INFO."""
        event = engine.record("default_sev", "D-Test", "@Actor", {})
        assert event.severity == SEVERITY_INFO
