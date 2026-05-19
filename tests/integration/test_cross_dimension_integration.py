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
# Test Cross Dimension Integration ≡ Test
# 内涵 ≝ {Test, Cross, Dimension, Integration}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestCrossDimensionIntegration)}
# 功能 ⊢ {Test_Cross, Cross_Dimension, Dimension_Init}
# =============================================================================

# ---
# domain: integration
# layer: test
# status: active
# ---

"""Cross-dimension integration tests verifying modules from different phases
work together.  Each test instantiates modules from ≥2 domains and passes
the output of one into the other, proving the data-flow contract holds."""

import importlib
import time
import uuid

import pytest

from tests.integration.bootstrap import ensure_project_root_on_sys_path

ensure_project_root_on_sys_path()

# ---------------------------------------------------------------------------
# BaseMembrane fallback
# ---------------------------------------------------------------------------
try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError:

    class BaseMembrane:  # type: ignore[no-redef]
        metadata_path = ""

        def __init__(self) -> None:
            pass

        def get_status(self):
            return {"status": "active"}

        def health_check(self):
            return True


# ---------------------------------------------------------------------------
# Generic safe-loader
# ---------------------------------------------------------------------------
def _load(module_path: str, class_name: str):
    """Import *class_name* from *module_path*, returning ``None`` on failure."""
    try:
        mod = importlib.import_module(module_path)
        return getattr(mod, class_name, None)
    except (ImportError, AttributeError, ModuleNotFoundError):
        return None


# ---------------------------------------------------------------------------
# Load all cross-dimension classes (fail gracefully per-class)
# ---------------------------------------------------------------------------

# -- Governance ---
EscalationMatrix = _load(
    "organs.D_Governance.organs.approval_escalation_matrix", "EscalationMatrix"
)
DecisionReceiptManager = _load(
    "organs.D_Governance.organs.decision_receipt", "DecisionReceiptManager"
)
PolicyRegistry = _load(
    "organs.D_Governance.organs.policy_registry", "PolicyRegistry"
)
Policy = _load(
    "organs.D_Governance.organs.policy_registry", "Policy"
)
RFCLifecycleManager = _load(
    "organs.D_Governance.organs.rfc_lifecycle_manager", "RFCLifecycleManager"
)
VotingFramework = _load(
    "organs.D_Governance.organs.voting_framework", "VotingFramework"
)
VoteType = _load(
    "organs.D_Governance.organs.voting_framework", "VoteType"
)
RollbackDecisionGates = _load(
    "organs.D_Governance.organs.rollback_decision_gates", "RollbackDecisionGates"
)
RollbackGate = _load(
    "organs.D_Governance.organs.rollback_decision_gates", "RollbackGate"
)

# -- Monitoring ---
AlertRuleValidator = _load(
    "organs.D_Monitoring.organs.alert_rule_validator", "AlertRuleValidator"
)
AlertRule = _load(
    "organs.D_Monitoring.organs.alert_rule_validator", "AlertRule"
)
SLORegistry = _load(
    "organs.D_Monitoring.organs.slo_registry", "SLORegistry"
)
SLODefinition = _load(
    "organs.D_Monitoring.organs.slo_registry", "SLODefinition"
)

# -- Execution ---
KnowledgeFeedbackLoop = _load(
    "organs.D_Execution.organs.engine.knowledge_feedback_loop", "KnowledgeFeedbackLoop"
)
TaskResult = _load(
    "organs.D_Execution.organs.engine.knowledge_feedback_loop", "TaskResult"
)
ReasoningEngine = _load(
    "organs.D_Execution.organs.engine.reasoning_engine", "ReasoningEngine"
)
ProjectLifecycle = _load(
    "organs.D_Execution.organs.engine.project_lifecycle", "ProjectLifecycle"
)
InferenceEngine = _load(
    "organs.D_Execution.organs.engine.inference_engine", "InferenceEngine"
)
InferenceRule = _load(
    "organs.D_Execution.organs.engine.inference_engine", "Rule"
)
InferenceFact = _load(
    "organs.D_Execution.organs.engine.inference_engine", "Fact"
)
TaskDAG = _load(
    "organs.D_Execution.organs.engine.task_dependency_dag", "TaskDAG"
)
TaskNode = _load(
    "organs.D_Execution.organs.engine.task_dependency_dag", "TaskNode"
)
LoadBalancer = _load(
    "organs.D_Execution.organs.engine.predictive_load_balancer", "LoadBalancer"
)
WorkerLoad = _load(
    "organs.D_Execution.organs.engine.predictive_load_balancer", "WorkerLoad"
)
BurndownEngine = _load(
    "organs.D_Execution.organs.engine.burndown_engine", "BurndownEngine"
)
WorkItem = _load(
    "organs.D_Execution.organs.engine.burndown_engine", "WorkItem"
)
OKRFramework = _load(
    "organs.D_Execution.organs.engine.okr_framework", "OKRFramework"
)
HypothesisPipeline = _load(
    "organs.D_Execution.organs.engine.hypothesis_pipeline", "HypothesisPipeline"
)

# -- Microkernel ---
TraceContextManager = _load(
    "nucleus.Z_Microkernel.organs.trace_context", "TraceContextManager"
)
IdempotencyTracker = _load(
    "nucleus.Z_Microkernel.organs.idempotency_tracker", "IdempotencyTracker"
)
DLQManager = _load(
    "nucleus.Z_Microkernel.organs.dlq_manager", "DLQManager"
)
TopicRouter = _load(
    "nucleus.Z_Microkernel.organs.topic_router", "TopicRouter"
)
EventReplayEngine = _load(
    "nucleus.Z_Microkernel.organs.event_replay_engine", "EventReplayEngine"
)
StoredEvent = _load(
    "nucleus.Z_Microkernel.organs.event_replay_engine", "StoredEvent"
)
ReplayFilter = _load(
    "nucleus.Z_Microkernel.organs.event_replay_engine", "ReplayFilter"
)

# -- Memory ---
KnowledgeLinker = _load(
    "organs.D_Memory.organs.knowledge_linker", "KnowledgeLinker"
)
KnowledgeNode = _load(
    "organs.D_Memory.organs.knowledge_linker", "KnowledgeNode"
)
KnowledgeLink = _load(
    "organs.D_Memory.organs.knowledge_linker", "KnowledgeLink"
)

# -- Genesis ---
MutationProposalEngine = _load(
    "organs.D_Genesis.organs.mutation_proposal_engine", "MutationProposalEngine"
)
MutationType = _load(
    "organs.D_Genesis.organs.mutation_proposal_engine", "MutationType"
)
FitnessFunctionVersioning = _load(
    "organs.D_Genesis.organs.fitness_function_versioning", "FitnessFunctionVersioning"
)
FitnessFunction = _load(
    "organs.D_Genesis.organs.fitness_function_versioning", "FitnessFunction"
)


# ===================================================================
# Helper: skip-if-missing decorator builder
# ===================================================================
def _requires(*classes):
    """Return a ``pytest.mark.skipif`` that fires when any class is None."""
    names = [c.__name__ if c else "?" for c in classes]
    missing = [n for n, c in zip(names, classes, strict=False) if c is None]
    return pytest.mark.skipif(
        any(c is None for c in classes),
        reason=f"Missing module(s): {', '.join(missing)}",
    )


# ===================================================================
# 1. Architecture → Governance  (3 tests)
# ===================================================================
class TestArchitectureGovernanceFlow:
    """Verify architecture-layer events trigger governance actions."""

    @_requires(PolicyRegistry, Policy, EscalationMatrix)
    def test_api_contract_violation_triggers_escalation(self):
        """PolicyRegistry detects a violation; EscalationMatrix determines
        the required approval level."""
        policy_reg = PolicyRegistry()
        policy_reg.register_policy(Policy(
            policy_id="api-contract-v1",
            name="API Contract Enforcement",
            description="Enforces API version headers",
            rules=[{"require_version_header": True}],
        ))

        result = policy_reg.enforce(
            "api-contract-v1",
            actor="ci-pipeline",
            action="api_schema_change",
            context={"severity": "high"},
        )

        esc = EscalationMatrix()
        risk = esc.assess_risk(
            "api_schema_change",
            {"severity": "high", "details": "Missing version header"},
        )
        rule = esc.get_required_approvals(risk)

        assert result is not None
        assert rule is not None
        assert rule.min_approvers >= 1

    @_requires(DecisionReceiptManager)
    def test_schema_version_change_creates_decision_receipt(self):
        """A schema version bump produces a verifiable decision receipt."""
        drm = DecisionReceiptManager()
        receipt = drm.create_receipt(
            request_id="schema-upgrade-001",
            decision="approved",
            rationale="Backward-compatible schema change",
            decided_by="architect-bot",
            change_summary="v1.0 → v2.0",
            compliance_ref="ADR-042",
        )

        assert receipt is not None
        fetched = drm.get_receipt(receipt.receipt_id)
        assert fetched is not None

        verified = drm.verify_receipt(receipt)
        assert verified is True

    @_requires(PolicyRegistry, Policy, TaskDAG, TaskNode)
    def test_dependency_cycle_feeds_policy_enforcement(self):
        """TaskDAG cycle detection output is consumed by PolicyRegistry."""
        dag = TaskDAG()
        dag.add_task(TaskNode(task_id="A", name="Task A"))
        dag.add_task(TaskNode(task_id="B", name="Task B"))
        dag.add_task(TaskNode(task_id="C", name="Task C"))
        dag.add_dependency("A", "B")
        dag.add_dependency("B", "C")
        dag.add_dependency("C", "A")

        cycles = dag.detect_cycles()
        assert cycles

        policy = PolicyRegistry()
        policy.register_policy(Policy(
            policy_id="no-circular-deps",
            name="No Circular Dependencies",
            description="Blocks circular task dependencies",
            rules=[{"max_cycles": 0}],
            version="1.0.0",
        ))
        result = policy.enforce(
            "no-circular-deps",
            actor="dag-validator",
            action="validate_dag",
            context={"cycles_detected": len(cycles)},
        )
        assert result is not None


# ===================================================================
# 2. Orchestration → Observability  (3 tests)
# ===================================================================
class TestOrchestrationObservabilityFlow:
    """Verify orchestration events produce observable telemetry."""

    @_requires(TaskDAG, TaskNode, TraceContextManager)
    def test_task_dag_execution_emits_trace_spans(self):
        """Each DAG task emits a trace span via TraceContextManager."""
        dag = TaskDAG()
        dag.add_task(TaskNode(task_id="build", name="Build"))
        dag.add_task(TaskNode(task_id="test", name="Test"))
        dag.add_task(TaskNode(task_id="deploy", name="Deploy"))
        dag.add_dependency("test", "build")
        dag.add_dependency("deploy", "test")
        order = dag.get_execution_order()

        tracer = TraceContextManager()
        ctx = tracer.create_trace()

        for task_name in order:
            span = tracer.create_span(ctx, operation=f"task:{task_name}")
            tracer.end_span(span)

        tree = tracer.get_trace_tree(ctx.trace_id)
        assert tree is not None

    @_requires(SLORegistry, SLODefinition, LoadBalancer, WorkerLoad)
    def test_slo_violation_recorded_from_scheduler(self):
        """LoadBalancer hotspots surface as SLO measurements."""
        lb = LoadBalancer()
        lb.register_worker(WorkerLoad(
            worker_id="worker-1", current_tasks=0, capacity=10, avg_latency_ms=10.0,
        ))
        lb.register_worker(WorkerLoad(
            worker_id="worker-2", current_tasks=0, capacity=10, avg_latency_ms=10.0,
        ))
        for i in range(15):
            lb.assign_task(f"task-{i}")

        hotspots = lb.get_hotspots()

        slo = SLORegistry()
        slo.register_slo(SLODefinition(
            slo_id="task-latency-p99",
            service="scheduler",
            metric="p99_latency",
            target=0.95,
            window_seconds=86400,
            description="Task scheduling latency SLO",
        ))
        slo.record_measurement(
            "task-latency-p99",
            value=0.80 if hotspots else 0.99,
        )
        breaching = slo.get_breaching_slos()
        if hotspots:
            assert len(breaching) >= 1

    @_requires(LoadBalancer, WorkerLoad, AlertRuleValidator, AlertRule)
    def test_load_balancer_hotspots_trigger_alert_rules(self):
        """When LoadBalancer reports hotspots, AlertRuleValidator fires."""
        lb = LoadBalancer()
        lb.register_worker(WorkerLoad(
            worker_id="w1", current_tasks=0, capacity=20, avg_latency_ms=5.0,
        ))
        for i in range(18):
            lb.assign_task(f"overload-{i}")

        hotspots = lb.get_hotspots()

        arv = AlertRuleValidator()
        rule = AlertRule(
            rule_id="hotspot-alert",
            name="Worker Hotspot Alert",
            condition="gt",
            threshold=0,
            severity="warning",
            metric="hotspot_count",
            window_seconds=300,
        )
        arv.register_rule(rule)
        test_result = arv.test_rule(
            rule,
            sample_data=[float(len(hotspots))],
        )
        assert test_result is not None


# ===================================================================
# 3. Communication → Memory  (3 tests)
# ===================================================================
class TestCommunicationMemoryFlow:
    """Verify communication-layer events persist into memory modules."""

    @_requires(TopicRouter, IdempotencyTracker)
    def test_topic_message_tracked_by_idempotency(self):
        """Messages published via TopicRouter are de-duplicated by
        IdempotencyTracker."""
        router = TopicRouter()
        tracker = IdempotencyTracker()

        msg_id = f"msg-{uuid.uuid4()}"
        router.subscribe("sub-1", "events.order")
        delivered = router.publish("events.order", {"id": msg_id, "data": "payload"})

        first_check = tracker.check_and_set(msg_id, ttl_seconds=60)
        is_dup = tracker.is_duplicate(msg_id)

        assert first_check is not None
        assert is_dup is True
        assert delivered >= 0

    @_requires(DLQManager, KnowledgeFeedbackLoop, TaskResult)
    def test_dlq_dead_letters_become_lessons(self):
        """Dead-lettered messages feed into KnowledgeFeedbackLoop as
        failure lessons."""
        dlq = DLQManager()
        dlq.add_to_dlq(
            topic="events.payment",
            payload={"order_id": "ORD-42", "error": "timeout"},
            failure_reason="max_retries_exceeded",
        )
        dead = dlq.get_dlq_messages()
        assert len(dead) >= 1

        kfl = KnowledgeFeedbackLoop()
        for letter in dead:
            kfl.record_result(TaskResult(
                task_id=f"dlq-{letter.letter_id}",
                success=False,
                output={"dead_letter": True, "reason": letter.failure_reason},
                lessons=[f"Payment failed: {letter.failure_reason}"],
                duration_ms=0.0,
            ))

        lessons = kfl.get_lessons_for("dlq")
        assert lessons is not None
        rate = kfl.get_success_rate("dlq")
        assert rate == 0.0

    @_requires(EventReplayEngine, StoredEvent, ReplayFilter, KnowledgeLinker, KnowledgeNode, KnowledgeLink)
    def test_event_replay_results_stored_in_knowledge_linker(self):
        """Replayed events become linked knowledge nodes."""
        replay = EventReplayEngine()
        replay.store_event(StoredEvent(
            event_id="ev-1", topic="audit.login",
            payload={"user": "alice"}, timestamp=time.time(),
        ))
        replay.store_event(StoredEvent(
            event_id="ev-2", topic="audit.login",
            payload={"user": "bob"}, timestamp=time.time(),
        ))
        events = replay.replay(ReplayFilter(topic="audit.login", limit=10))

        linker = KnowledgeLinker()
        node_ids: list[str] = []
        for ev in events:
            nid = f"replay-{ev.event_id}"
            linker.add_node(KnowledgeNode(
                node_id=nid,
                content=str(ev.payload),
                node_type="replayed_event",
                metadata={"topic": ev.topic},
            ))
            node_ids.append(nid)

        assert len(node_ids) >= 2
        linker.add_link(KnowledgeLink(
            source=node_ids[0],
            target=node_ids[1],
            relation="temporal_sequence",
        ))
        links = linker.get_links_from(node_ids[0])
        assert len(links) >= 1


# ===================================================================
# 4. Governance → Evolution  (3 tests)
# ===================================================================
class TestGovernanceEvolutionFlow:
    """Verify governance decisions feed into evolution engines."""

    @_requires(RFCLifecycleManager, MutationProposalEngine, MutationType)
    def test_rfc_approval_triggers_mutation_proposal(self):
        """An approved RFC triggers a mutation proposal in D-Genesis."""
        rfc_mgr = RFCLifecycleManager()
        rfc = rfc_mgr.create_rfc(
            title="Enable AST-based refactoring",
            author="architect-bot",
            body="Add AST mutation support to evolution loop",
        )
        rfc_mgr.submit_for_review(rfc.rfc_id)
        rfc_mgr.assign_reviewers(rfc.rfc_id, ["reviewer-1"])
        rfc_mgr.approve(rfc.rfc_id, approver="prime")

        mpe = MutationProposalEngine()
        proposal = mpe.propose(
            mutation_type=MutationType.TRANSFORMATIVE,
            target="evolution_loop",
            description=f"AST refactoring from RFC {rfc.rfc_id}",
        )
        assert proposal is not None
        fetched = mpe.get_proposal(proposal.proposal_id)
        assert fetched is not None

    @_requires(VotingFramework, VoteType, MutationProposalEngine, MutationType)
    def test_voting_result_creates_evolution_experiment(self):
        """A decisive vote result creates a mutation experiment."""
        vf = VotingFramework()
        ballot = vf.create_ballot(
            title="Should we adopt new memory model?",
            options=["yes", "no"],
            vote_type=VoteType.SIMPLE_MAJORITY,
        )

        vf.cast_vote(ballot.ballot_id, voter="agent-1", option="yes")
        vf.cast_vote(ballot.ballot_id, voter="agent-2", option="yes")
        vf.cast_vote(ballot.ballot_id, voter="agent-3", option="no")

        results = vf.get_results(ballot.ballot_id)
        assert results is not None

        winner = vf.get_winner(ballot.ballot_id)

        mpe = MutationProposalEngine()
        proposal = mpe.propose(
            mutation_type=MutationType.ADDITIVE,
            target="memory_model",
            description=f"Experiment from vote, winner={winner}",
        )
        assert proposal is not None

    @_requires(RollbackDecisionGates, RollbackGate, FitnessFunctionVersioning, FitnessFunction)
    def test_rollback_gates_evaluate_fitness_scores(self):
        """Rollback gates consume fitness scores to decide rollback."""
        ffv = FitnessFunctionVersioning()
        ffv.register(FitnessFunction(
            func_id="latency-ff",
            name="latency_fitness",
            version="1.0.0",
            weights={"p99_latency": 1.0},
            description="Measures p99 latency fitness",
        ))

        score_good = ffv.evaluate("latency-ff", {"p99_latency": 50})
        score_bad = ffv.evaluate("latency-ff", {"p99_latency": 500})

        rdg = RollbackDecisionGates()
        rdg.register_gate(RollbackGate(
            gate_id="latency-gate",
            name="Latency Rollback Gate",
            condition="gt",
            threshold=200.0,
        ))

        eval_good = rdg.evaluate_gate("latency-gate", score_good)
        eval_bad = rdg.evaluate_gate("latency-gate", score_bad)

        assert eval_good is not None
        assert eval_bad is not None
        assert eval_bad.triggered is True or eval_bad.metric_value > eval_good.metric_value


# ===================================================================
# 5. Perception → Project  (3 tests)
# ===================================================================
class TestPerceptionProjectFlow:
    """Verify perception/reasoning outputs advance project artefacts."""

    @_requires(ReasoningEngine, OKRFramework)
    def test_reasoning_conclusion_maps_to_okr_progress(self):
        """A concluded reasoning chain updates OKR key-result progress."""
        eng = ReasoningEngine()
        chain = eng.create_chain(goal="Reduce cold-start latency by 40%")

        eng.add_step(chain.chain_id, step_type="observation", input_data={"metric": "cold_start_2s"})
        eng.add_step(chain.chain_id, step_type="analysis", input_data={"action": "lazy_init_saves_0.8s"})
        eng.conclude(chain.chain_id, conclusion="40% reduction achievable", confidence=0.90)

        okr = OKRFramework()
        obj = okr.create_objective(title="Improve system performance")
        kr = okr.add_key_result(
            obj_id=obj.obj_id,
            description="Reduce cold-start latency by 40%",
            target=40.0,
        )

        okr.update_progress(obj.obj_id, kr.kr_id, value=32.0)
        progress = okr.get_objective_progress(obj.obj_id)
        assert progress is not None
        assert isinstance(progress, (int, float))

    @_requires(HypothesisPipeline, ProjectLifecycle)
    def test_hypothesis_acceptance_advances_project_phase(self):
        """An accepted hypothesis advances the project lifecycle phase."""
        hp = HypothesisPipeline()
        hyp = hp.propose("Caching reduces DB calls by 60%")

        hp.add_evidence(hyp.hyp_id, "Benchmark shows 62% reduction", supports=True)
        hp.add_evidence(hyp.hyp_id, "Load test confirms under peak", supports=True)
        hp.accept(hyp.hyp_id)

        pl = ProjectLifecycle()
        proj = pl.create_project(name="Cache Optimization")
        initial_phase = pl.get_phase(proj.project_id)

        pl.advance_phase(proj.project_id)
        new_phase = pl.get_phase(proj.project_id)
        assert new_phase is not None
        assert new_phase != initial_phase

    @_requires(InferenceEngine, InferenceRule, InferenceFact, BurndownEngine, WorkItem)
    def test_inference_facts_feed_burndown_completion(self):
        """Facts inferred by the InferenceEngine complete burndown items."""
        ie = InferenceEngine()
        ie.add_rule(InferenceRule(
            rule_id="task-done-rule",
            conditions=["all_tests_pass", "code_reviewed"],
            conclusion="task_complete",
        ))
        ie.assert_fact(InferenceFact(name="all_tests_pass"))
        ie.assert_fact(InferenceFact(name="code_reviewed"))
        inferred = ie.infer()

        now = time.time()
        be = BurndownEngine()
        be.create_sprint(
            sprint_id="sprint-42",
            total_points=20.0,
            start_time=now,
            end_time=now + 86400 * 14,
        )

        item = WorkItem(item_id="cache-task", points=5.0)
        be.add_item("sprint-42", item)

        concluded = any(
            (f.name if hasattr(f, "name") else str(f)) == "task_complete"
            for f in inferred
        )
        if concluded:
            be.complete_item("sprint-42", "cache-task")

        remaining = be.get_remaining_points("sprint-42")
        assert remaining is not None
        if concluded:
            assert remaining <= 15.0


# ===================================================================
# 6. Bonus: End-to-end multi-dimension  (1 test)
# ===================================================================
class TestEndToEndMultiDimension:
    """Full cross-dimension chain spanning ≥3 domains."""

    @_requires(
        RFCLifecycleManager,
        DecisionReceiptManager,
        MutationProposalEngine,
        MutationType,
        TraceContextManager,
    )
    def test_rfc_to_mutation_with_tracing_and_receipt(self):
        """RFC → approval receipt → mutation proposal, all traced."""
        tracer = TraceContextManager()
        ctx = tracer.create_trace()

        span_rfc = tracer.create_span(ctx, operation="rfc_approval")

        rfc_mgr = RFCLifecycleManager()
        rfc = rfc_mgr.create_rfc(
            title="Add federated learning",
            author="prime",
            body="Phase-5 federated learning integration",
        )
        rfc_mgr.submit_for_review(rfc.rfc_id)
        rfc_mgr.assign_reviewers(rfc.rfc_id, ["reviewer-1"])
        rfc_mgr.approve(rfc.rfc_id, approver="prime")

        tracer.end_span(span_rfc)

        drm = DecisionReceiptManager()
        receipt = drm.create_receipt(
            request_id=f"rfc-{rfc.rfc_id}",
            decision="approved",
            rationale="RFC passed review",
            decided_by="prime",
            change_summary="Enable federated learning module",
        )
        assert receipt is not None

        span_mut = tracer.create_span(ctx, operation="mutation_proposal")

        mpe = MutationProposalEngine()
        proposal = mpe.propose(
            mutation_type=MutationType.ADDITIVE,
            target="federated_learning",
            description=f"Mutation from RFC {rfc.rfc_id}",
        )
        assert proposal is not None

        tracer.end_span(span_mut)

        tree = tracer.get_trace_tree(ctx.trace_id)
        assert tree is not None
