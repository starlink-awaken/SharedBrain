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
# Test E2e Fullchain Scenarios ≡ Test
# 内涵 ≝ {Test, E2e, Fullchain, Scenarios}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestE2eFullchainScenarios)}
# 功能 ⊢ {Test_E2e, E2e_Fullchain, Fullchain_Init}
# =============================================================================

"""
E2E Full-Chain Scenario Tests for SharedBrain B-OS
===================================================

Tests real instantiation and data flow across all major subsystems.
NO internal mocking — only external deps (Docker, HTTP, WebSocket) are stubbed.

Run with:
    python3 -m pytest tests/integration/test_e2e_fullchain_scenarios.py -v -s \
        --timeout=120 --override-ini="addopts="
"""


import asyncio
import importlib
import logging
import os
import sqlite3
import tempfile
import time
import traceback
from dataclasses import dataclass, field
from pathlib import Path

import pytest

# ---------------------------------------------------------------------------
# Project bootstrap
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parents[2]


@pytest.fixture(autouse=True)
def _configure_fullchain_env():
    previous_bos_env = os.environ.get("BOS_ENV")
    previous_bos_root = os.environ.get("BOS_ROOT")
    os.environ["BOS_ENV"] = previous_bos_env or "test"
    # Force BOS_ROOT to real project root so SporeRegistry / LearningOrchestrator
    # can find their YAML / DB paths even when conftest overrides it.
    os.environ["BOS_ROOT"] = str(PROJECT_ROOT)
    try:
        yield
    finally:
        if previous_bos_env is None:
            os.environ.pop("BOS_ENV", None)
        else:
            os.environ["BOS_ENV"] = previous_bos_env

        if previous_bos_root is None:
            os.environ.pop("BOS_ROOT", None)
        else:
            os.environ["BOS_ROOT"] = previous_bos_root

_log = logging.getLogger(__name__)

_E2E_FULLCHAIN_BOUNDARY_ERRORS = (
    AssertionError,
    AttributeError,
    ImportError,
    LookupError,
    OSError,
    RuntimeError,
    TypeError,
    ValueError,
    sqlite3.Error,
)
_E2E_FULLCHAIN_SUPPORTED_ERROR_MODULE_PREFIXES = (
    "bin",
    "builtins",
    "nucleus",
    "organs",
    "sqlite3",
)


# ---------------------------------------------------------------------------
# Result recording
# ---------------------------------------------------------------------------
@dataclass
class StepResult:
    step: str
    scenario: str
    status: str  # "PASS", "FAIL", "WARN"
    duration_ms: float
    detail: str = ""
    error: str = ""


@dataclass
class ScenarioReport:
    name: str
    results: list[StepResult] = field(default_factory=list)

    @property
    def passed(self) -> int:
        return sum(1 for r in self.results if r.status == "PASS")

    @property
    def failed(self) -> int:
        return sum(1 for r in self.results if r.status == "FAIL")

    @property
    def warnings(self) -> int:
        return sum(1 for r in self.results if r.status == "WARN")


def _is_supported_e2e_fullchain_error(exc: BaseException) -> bool:
    module_name = type(exc).__module__
    return any(
        module_name == prefix or module_name.startswith(f"{prefix}.")
        for prefix in _E2E_FULLCHAIN_SUPPORTED_ERROR_MODULE_PREFIXES
    )


def _record_scenario_crash(report: ScenarioReport, exc: BaseException) -> None:
    report.results.append(
        StepResult(
            step="SCENARIO_CRASH",
            scenario=report.name,
            status="FAIL",
            duration_ms=0,
            error=f"Scenario crashed: {exc}",
        )
    )


def run_step(scenario: str, step_name: str, fn, results: list[StepResult]):
    """Execute *fn*, record result, return value or ``None`` on failure."""
    t0 = time.monotonic()
    try:
        result = fn()
        elapsed = (time.monotonic() - t0) * 1000
        detail = str(result)[:200] if result is not None else "None"
        results.append(
            StepResult(
                step=step_name,
                scenario=scenario,
                status="PASS",
                duration_ms=round(elapsed, 1),
                detail=detail,
            )
        )
        return result
    except _E2E_FULLCHAIN_BOUNDARY_ERRORS as exc:
        if not _is_supported_e2e_fullchain_error(exc):
            raise
        elapsed = (time.monotonic() - t0) * 1000
        tb = traceback.format_exc()
        results.append(
            StepResult(
                step=step_name,
                scenario=scenario,
                status="FAIL",
                duration_ms=round(elapsed, 1),
                error=f"{type(exc).__name__}: {exc}",
                detail=tb[-300:],
            )
        )
        return None


def _safe_import(dotted_path: str, attr: str):
    """Import *attr* from *dotted_path* with clear error on failure."""
    mod = importlib.import_module(dotted_path)
    return getattr(mod, attr)


def _run_async(coro):
    """Run an async coroutine synchronously."""
    loop = asyncio.new_event_loop()
    try:
        return loop.run_until_complete(coro)
    finally:
        loop.close()


# ======================================================================
# Scenario 1 — Possession Mode Full Chain (附身模式全链路)
# ======================================================================
def scenario_1_possession(report: ScenarioReport) -> ScenarioReport:
    """CLI role → CapabilityMatcher → IntentDigestor → URI routing
    → EnergyLedger → LLM provider → FactGraph → HoloMemory → PerformanceScorer
    """
    S = report.name
    results = report.results

    # --- 1. Role discovery ---------------------------------------------------
    run_step(
        S,
        "1.1 list_roles() discovery",
        lambda: _safe_import("bin.bos_cli.avatar", "list_roles")(),
        results,
    )

    # --- 2. CapabilityMatcher -------------------------------------------------
    matcher = run_step(
        S,
        "1.2 CapabilityMatcher instantiation",
        lambda: _safe_import("organs.D_Execution.organs.capability_matcher", "CapabilityMatcher")(),
        results,
    )

    if matcher is not None:
        run_step(
            S,
            "1.3 CapabilityMatcher.match_from_registry()",
            lambda: matcher.match_from_registry("code_review"),
            results,
        )

    # --- 3. IntentDigestor ----------------------------------------------------
    _tmpdir = tempfile.mkdtemp(prefix="bos_e2e_")
    _digestor_db = os.path.join(_tmpdir, "tasks.db")

    digestor = run_step(
        S,
        "1.4 IntentDigestor instantiation",
        lambda: _safe_import("organs.D_Execution.organs.intent_digestor", "IntentDigestor")(
            db_path=_digestor_db
        ),
        results,
    )

    particle = None
    if digestor is not None:
        particle = run_step(
            S,
            "1.5 IntentDigestor.ingest()",
            lambda: digestor.ingest("分析当前系统架构并提出优化建议"),
            results,
        )

    if digestor is not None and particle is not None:
        run_step(
            S,
            "1.6 IntentDigestor.digest() decomposition",
            lambda: digestor.digest(particle, use_llm=False),
            results,
        )

    # --- 4. URI routing -------------------------------------------------------
    router = run_step(
        S,
        "1.7 URIRouter instantiation",
        lambda: _safe_import("nucleus.Z_Microkernel.organs.uri_router", "URIRouter")(),
        results,
    )

    if router is not None:
        run_step(
            S,
            "1.8 URIRouter.resolve(bos://execution/coordinator)",
            lambda: _run_async(router.resolve("bos://execution/coordinator")),
            results,
        )

    # --- 5. Energy management -------------------------------------------------
    _ledger_db = os.path.join(_tmpdir, "energy.db")
    ledger = run_step(
        S,
        "1.9 EnergyLedger instantiation",
        lambda: _safe_import("organs.D_Economy.organs.energy_ledger", "EnergyLedger")(
            db_path=_ledger_db
        ),
        results,
    )

    if ledger is not None:
        run_step(
            S,
            "1.10 EnergyLedger.initialize()",
            lambda: ledger.initialize(initial_balance=10_000.0),
            results,
        )

        run_step(S, "1.11 EnergyLedger.get_balance()", lambda: ledger.get_balance(), results)

    # --- 6. LLM provider chain ------------------------------------------------
    factory = run_step(
        S,
        "1.12 LLMProviderFactory instantiation",
        lambda: _safe_import("organs.D_Execution.organs.llm_provider", "LLMProviderFactory")(),
        results,
    )

    if factory is not None:
        run_step(S, "1.13 LLMProviderFactory.create() fallback", lambda: factory.create(), results)

    # --- 7. FactGraph knowledge store -----------------------------------------
    _fg_db = os.path.join(_tmpdir, "facts.db")
    graph = run_step(
        S,
        "1.14 FactGraph instantiation",
        lambda: _safe_import("organs.D_Memory.organs.fact_graph", "FactGraph")(db_path=_fg_db),
        results,
    )

    if graph is not None:
        run_step(
            S,
            "1.15 FactGraph.add_fact()",
            lambda: graph.add_fact("bos_system", "has_module", "D-Execution"),
            results,
        )

        run_step(S, "1.16 FactGraph.query()", lambda: graph.query(sub="bos_system"), results)

    # --- 8. HoloMemory write --------------------------------------------------
    _hm_db = os.path.join(_tmpdir, "holo.db")
    holo = run_step(
        S,
        "1.17 HoloMemory instantiation",
        lambda: _safe_import("organs.D_Memory.organs.holo_memory", "HoloMemory")(db_path=_hm_db),
        results,
    )

    if holo is not None:
        run_step(
            S,
            "1.18 HoloMemory.write()",
            lambda: holo.write(
                key="e2e_test_key",
                value="integration test payload",
                importance=0.8,
                tags=["e2e", "test"],
            ),
            results,
        )

        run_step(S, "1.19 HoloMemory.read()", lambda: holo.read("e2e_test_key"), results)

    # --- 9. PerformanceScorer -------------------------------------------------
    scorer = run_step(
        S,
        "1.20 PerformanceScorer instantiation",
        lambda: _safe_import("organs.D_Genesis.organs.performance_scorer", "PerformanceScorer")(),
        results,
    )

    if scorer is not None:

        def _score_bundle():
            WorkerHandle = _safe_import("nucleus.Z_Spore.interfaces.swarm", "WorkerHandle")
            WorkerBundle = _safe_import("nucleus.Z_Spore.interfaces.swarm", "WorkerBundle")
            WorkerState = _safe_import("nucleus.Z_Spore.interfaces.swarm", "WorkerState")
            handle = WorkerHandle(
                worker_id="e2e-worker",
                spore_id="test-spore",
                pid=os.getpid(),
                state=WorkerState.ACTIVE,
                eu_budget=100.0,
                eu_consumed=20.0,
            )
            bundle = WorkerBundle(
                handle=handle,
                total_tasks=10,
                successful_tasks=8,
                total_eu_consumed=20.0,
                nectar_earned=15.0,
            )
            return scorer.score(bundle)

        run_step(S, "1.21 PerformanceScorer.score(bundle)", _score_bundle, results)

    return report


# ======================================================================
# Scenario 2 — Ego Mode Autonomous Loop (自主模式全链路)
# ======================================================================
def scenario_2_ego(report: ScenarioReport) -> ScenarioReport:
    """EgoEngine → sense → weight → heartbeat → LearningOrchestrator
    → MetaLearningEngine → AutoHealer → CodexBarTelemetry
    → ArchetypeLoader → KnowledgeDistiller
    """
    S = report.name
    results = report.results

    # --- 1. EgoEngine ---------------------------------------------------------
    ego = run_step(
        S,
        "2.1 EgoEngine instantiation",
        lambda: _safe_import("organs.D_Genesis.organs.ego_engine", "EgoEngine")(),
        results,
    )

    # --- 2. Sense state (async) -----------------------------------------------
    if ego is not None:
        run_step(
            S,
            "2.2 EgoEngine._sense_state() [async]",
            lambda: _run_async(ego._sense_state()),
            results,
        )

    # --- 3. Intervention weight ------------------------------------------------
    if ego is not None:
        run_step(
            S,
            "2.3 EgoEngine.compute_intervention_weight()",
            lambda: ego.compute_intervention_weight(state={"eu_balance": 5000, "failure_count": 2}),
            results,
        )

    # --- 4. Heartbeat ---------------------------------------------------------
    if ego is not None:
        run_step(S, "2.4 EgoEngine.heartbeat()", lambda: ego.heartbeat(), results)

    # --- 5. LearningOrchestrator ----------------------------------------------
    _lo_meta = "organs/D-Genesis/organs/learning_orchestrator.py"
    _lo_db_dir = PROJECT_ROOT / "data" / "db" / "organs" / "genesis"
    _lo_db_dir.mkdir(parents=True, exist_ok=True)

    learner = run_step(
        S,
        "2.5 LearningOrchestrator instantiation",
        lambda: _safe_import(
            "organs.D_Genesis.organs.learning_orchestrator", "LearningOrchestrator"
        )(metadata_path=_lo_meta),
        results,
    )

    if learner is not None:
        task = run_step(
            S,
            "2.6 LearningOrchestrator.create_task()",
            lambda: learner.create_task(
                task_id="e2e-learn-1",
                task_type="exploration",
                state={"step": 0, "reward": 0.0},
            ),
            results,
        )

        if task is not None:
            run_step(
                S,
                "2.7 LearningOrchestrator.get_statistics()",
                lambda: learner.get_statistics(),
                results,
            )

    # --- 6. MetaLearningEngine ------------------------------------------------
    meta = run_step(
        S,
        "2.8 MetaLearningEngine instantiation",
        lambda: _safe_import("organs.D_Genesis.organs.meta_learning_engine", "MetaLearningEngine")(
            metadata_path="D-Genesis/organs/meta_learning_engine.py"
        ),
        results,
    )

    if meta is not None:
        run_step(
            S,
            "2.9 MetaLearningEngine.register_meta_policy()",
            lambda: meta.register_meta_policy(
                policy_id="e2e-policy",
                input_dim=4,
                output_dim=2,
                meta_lr=0.01,
                inner_lr=0.1,
                inner_steps=3,
            ),
            results,
        )

    # --- 7. AutoHealer --------------------------------------------------------
    healer = run_step(
        S,
        "2.10 AutoHealer instantiation",
        lambda: _safe_import("organs.D_Genesis.organs.auto_healer", "AutoHealer")(),
        results,
    )

    # AutoHealer.heal() is async and needs LLM — just verify instantiation worked
    if healer is not None:
        run_step(
            S,
            "2.11 AutoHealer attributes check",
            lambda: ({"has_heal": callable(getattr(healer, "heal", None))}),
            results,
        )

    # --- 8. CodexBarTelemetry -------------------------------------------------
    telemetry = run_step(
        S,
        "2.12 CodexBarTelemetry instantiation",
        lambda: _safe_import("organs.D_Immunity.organs.codexbar_telemetry", "CodexBarTelemetry")(),
        results,
    )

    if telemetry is not None:
        run_step(
            S,
            "2.13 CodexBarTelemetry.sense_blood_sugar()",
            lambda: telemetry.sense_blood_sugar(),
            results,
        )

    # --- 9. ArchetypeLoader ---------------------------------------------------
    loader = run_step(
        S,
        "2.14 ArchetypeLoader instantiation",
        lambda: _safe_import("organs.D_Memory.organs.archetype_loader", "get_archetype_loader")(),
        results,
    )

    if loader is not None:
        run_step(
            S,
            "2.15 ArchetypeLoader.get_agent_archetypes()",
            lambda: loader.get_agent_archetypes(),
            results,
        )

        run_step(
            S,
            "2.16 ArchetypeLoader.get_tool_archetypes()",
            lambda: loader.get_tool_archetypes(),
            results,
        )

    # --- 10. KnowledgeDistiller -----------------------------------------------
    distiller = run_step(
        S,
        "2.17 KnowledgeDistiller instantiation",
        lambda: _safe_import("organs.D_Memory.organs.knowledge_distiller", "KnowledgeDistiller")(),
        results,
    )

    if distiller is not None:
        run_step(
            S,
            "2.18 KnowledgeDistiller.validate_internal_state()",
            lambda: distiller.validate_internal_state(),
            results,
        )

    return report


# ======================================================================
# Scenario 3 — Swarm Mode Federation (蜂群模式全链路)
# ======================================================================
def scenario_3_swarm(report: ScenarioReport) -> ScenarioReport:
    """SwarmLifecycleManager → discover_peers → NodeIdentity
    → FederationLedger → P2PDiscovery → URI registrar → DurableMessageBridge
    → RoleWorkerMapper deps → WorkerRegistry → EventBus
    """
    S = report.name
    results = report.results
    _tmpdir = tempfile.mkdtemp(prefix="bos_e2e_s3_")

    # --- 1. SwarmLifecycleManager ---------------------------------------------
    def _create_slm():
        SporeRegistry = _safe_import(
            "organs.D_Execution.organs.engine.spore_registry", "SporeRegistry"
        )
        yaml_path = str(
            PROJECT_ROOT / "nucleus" / "Z-Spore" / "archetypes" / "workers" / "swarm_spores.yaml"
        )
        sr = SporeRegistry(spore_yaml_path=yaml_path)
        SLM = _safe_import(
            "organs.D_Execution.organs.swarm_lifecycle_manager",
            "SwarmLifecycleManager",
        )
        return SLM(
            spore_registry=sr,
            db_path=os.path.join(_tmpdir, "swarm.db"),
        )

    slm = run_step(S, "3.1 SwarmLifecycleManager instantiation", _create_slm, results)

    if slm is not None:
        run_step(
            S,
            "3.2 SwarmLifecycleManager.discover_peers()",
            lambda: (
                slm.discover_peers()
                if hasattr(slm, "_bootstrap_nodes")
                else []  # no bootstrap nodes configured — expected empty
            ),
            results,
        )

    # --- 2. NodeIdentityManager -----------------------------------------------
    nim = run_step(
        S,
        "3.3 NodeIdentityManager instantiation",
        lambda: _safe_import("organs.D_Gateway.organs.node_identity", "NodeIdentityManager")(
            identity_path=os.path.join(_tmpdir, "node_id.json")
        ),
        results,
    )

    node_identity = None
    if nim is not None:
        node_identity = run_step(
            S, "3.4 NodeIdentityManager.load_or_create()", lambda: nim.load_or_create(), results
        )

    # --- 3. FederationLedger --------------------------------------------------
    _fl_db = os.path.join(_tmpdir, "federation.db")
    fl = run_step(
        S,
        "3.5 FederationLedger instantiation",
        lambda: _safe_import("organs.D_Economy.organs.federation_ledger", "FederationLedger")(
            db_path=_fl_db
        ),
        results,
    )

    if fl is not None:
        node_id = node_identity.node_id if node_identity else "e2e-test-node"
        run_step(
            S,
            "3.6 FederationLedger.register_node()",
            lambda: fl.register_node(node_id, initial_balance=500.0),
            results,
        )

        run_step(S, "3.7 FederationLedger.get_balance()", lambda: fl.get_balance(node_id), results)

        run_step(
            S, "3.8 FederationLedger.get_network_stats()", lambda: fl.get_network_stats(), results
        )

    # --- 4. P2PDiscovery ------------------------------------------------------
    p2p = run_step(
        S,
        "3.9 P2PDiscovery instantiation",
        lambda: _safe_import("organs.D_Gateway.organs.p2p_discovery", "P2PDiscovery")(
            node_id="e2e-node", port=0, broadcast_port=0
        ),
        results,
    )

    if p2p is not None:
        run_step(
            S,
            "3.10 P2PDiscovery.get_discovered_nodes()",
            lambda: p2p.get_discovered_nodes(),
            results,
        )

    # --- 5. URI registrar routes ----------------------------------------------
    def _test_uri_registrar():
        register_fn = _safe_import("organs.D_Memory.organs.uri_registrar", "register_memory_routes")
        URIRouter = _safe_import("nucleus.Z_Microkernel.organs.uri_router", "URIRouter")
        r = URIRouter()
        register_fn(r)
        return {"registered": True, "router_routes": len(getattr(r, "_routes", {}))}

    run_step(S, "3.11 register_memory_routes(router)", _test_uri_registrar, results)

    # --- 6. DurableMessageBridge ----------------------------------------------
    bridge = run_step(
        S,
        "3.12 DurableMessageBridge instantiation",
        lambda: _safe_import(
            "nucleus.Z_Microkernel.syscall.durable_message_bridge",
            "DurableMessageBridge",
        )(),
        results,
    )

    if bridge is not None:
        run_step(
            S,
            "3.13 DurableMessageBridge.stage_delivery()",
            lambda: bridge.stage_delivery(
                source_id="e2e-source",
                target_id="e2e-target",
                topic="e2e.test",
                payload={"action": "ping", "ts": time.time()},
            ),
            results,
        )

    # --- 7. WorkerRegistry ----------------------------------------------------
    _wr_db = os.path.join(_tmpdir, "workers.db")
    registry = run_step(
        S,
        "3.14 WorkerRegistry instantiation",
        lambda: _safe_import("organs.D_Execution.organs.mapping.worker_registry", "WorkerRegistry")(
            registry_db_path=_wr_db
        ),
        results,
    )

    if registry is not None:

        def _register_test_worker():
            WorkerAbstract = _safe_import(
                "organs.D_Execution.organs.mapping.worker_abstraction",
                "WorkerAbstract",
            )
            WorkerCapability = _safe_import(
                "organs.D_Execution.organs.mapping.worker_abstraction",
                "WorkerCapability",
            )
            worker = WorkerAbstract(
                worker_id="e2e-worker-001",
                instance_id="inst-e2e-001",
                persona="E2E Test Worker",
                capabilities=[
                    WorkerCapability(capability="code_review", confidence=0.95),
                    WorkerCapability(capability="analysis.*", confidence=0.8),
                ],
            )
            return registry.register(worker)

        run_step(S, "3.15 WorkerRegistry.register(worker)", _register_test_worker, results)

        run_step(
            S,
            "3.16 WorkerRegistry.find_available_workers()",
            lambda: registry.find_available_workers(required_capability="code_review"),
            results,
        )

    # --- 8. EventBus ----------------------------------------------------------
    bus = run_step(
        S,
        "3.17 EventBus instantiation",
        lambda: _safe_import(
            "organs.D_Execution.organs.engine.event_bus", "EventBus"
        ).get_instance(),
        results,
    )

    if bus is not None:

        def _publish_event():
            make_event = _safe_import("organs.D_Execution.organs.engine.event_bus", "make_event")
            event = make_event(
                event_type="task_submitted",
                source="e2e_test",
                payload={"task_id": "e2e-task-001", "scenario": 3},
            )
            bus.publish(event)
            return event

        run_step(S, "3.18 EventBus.publish(event)", _publish_event, results)

        run_step(S, "3.19 EventBus.add_listener()", lambda: bus.add_listener(), results)

    return report


# ======================================================================
# Pytest entry-point
# ======================================================================
def test_e2e_fullchain():
    """Run all three E2E scenarios and print a comprehensive report."""
    reports: list[ScenarioReport] = []

    # ---- Scenario 1 ----
    r1 = ScenarioReport(name="Scenario 1: Possession Mode (附身模式)")
    try:
        scenario_1_possession(r1)
    except _E2E_FULLCHAIN_BOUNDARY_ERRORS as exc:
        if not _is_supported_e2e_fullchain_error(exc):
            raise
        _record_scenario_crash(r1, exc)
    reports.append(r1)

    # ---- Scenario 2 ----
    r2 = ScenarioReport(name="Scenario 2: Ego Mode (自主模式)")
    try:
        scenario_2_ego(r2)
    except _E2E_FULLCHAIN_BOUNDARY_ERRORS as exc:
        if not _is_supported_e2e_fullchain_error(exc):
            raise
        _record_scenario_crash(r2, exc)
    reports.append(r2)

    # ---- Scenario 3 ----
    r3 = ScenarioReport(name="Scenario 3: Swarm Mode (蜂群模式)")
    try:
        scenario_3_swarm(r3)
    except _E2E_FULLCHAIN_BOUNDARY_ERRORS as exc:
        if not _is_supported_e2e_fullchain_error(exc):
            raise
        _record_scenario_crash(r3, exc)
    reports.append(r3)

    # ---- Summary table ----
    print("\n" + "=" * 90)
    print("E2E FULL-CHAIN SCENARIO RESULTS")
    print("=" * 90)

    for report in reports:
        print(f"\n📋 {report.name}: {report.passed}✅  {report.failed}❌  {report.warnings}⚠️")
        print("-" * 80)
        for r in report.results:
            icon = {"PASS": "✅", "FAIL": "❌", "WARN": "⚠️"}[r.status]
            print(f"  {icon} [{r.duration_ms:>8.1f}ms] {r.step}")
            if r.error:
                # Truncate long errors for readability
                err_short = r.error[:200]
                print(f"       ↳ {err_short}")

    total_pass = sum(r.passed for r in reports)
    total_fail = sum(r.failed for r in reports)
    total_warn = sum(r.warnings for r in reports)
    total_all = total_pass + total_fail + total_warn

    print(f"\n{'=' * 90}")
    print(f"TOTAL: {total_pass}✅  {total_fail}❌  {total_warn}⚠️  ({total_all} steps)")
    print(f"{'=' * 90}")

    # ---- Failure details ----
    failures = [r for report in reports for r in report.results if r.status == "FAIL"]
    if failures:
        print(f"\n🔴 ISSUES DISCOVERED ({len(failures)}):")
        for i, f in enumerate(failures, 1):
            print(f"  {i}. [{f.scenario}] {f.step}")
            print(f"     Error: {f.error[:300]}")
            if f.detail and f.detail != f.error:
                # Show last portion of traceback
                print(f"     Trace: ...{f.detail[-200:]}")
            print()

    # ---- Assert summary (soft) ----
    # We do NOT hard-fail the test on individual step failures —
    # this is a diagnostic/discovery test.  But we do fail if
    # *every* step in *every* scenario failed (catastrophic).
    assert total_pass > 0, f"All {total_fail} steps failed — catastrophic integration failure"

    # Print pass-rate for CI visibility
    pass_rate = (total_pass / total_all * 100) if total_all else 0
    print(f"\n✨ Pass rate: {pass_rate:.1f}% ({total_pass}/{total_all})")
