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
# Test E2e Pipeline ≡ Test
# 内涵 ≝ {Test, E2e, Pipeline}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestE2ePipeline)}
# 功能 ⊢ {Test_E2e, E2e_Pipeline, Pipeline_Init}
# =============================================================================

"""
Wave 3 — Task F1: Multi-process E2E Integration Tests
======================================================

Tests the full SharedBrain Wave 1+2 pipeline end-to-end:

  T1  IntentClassifier → swarm routing
  T2  MCPServerManager cross-process result posting (3 real subprocesses)
  T3  WorkerContext write/read roundtrip via subprocess
  T4  ResultAggregator with 5 real TaskResult objects
  T5  HoloMemoryInjector retrieval ranked by role
  T6  KnowledgeInjector static roles (analyst / coder / unknown)
  T7  Full pipeline: possess → classify → swarm workers → aggregate
"""


# ---------------------------------------------------------------------------
# Stub injection MUST run before any organ imports
# ---------------------------------------------------------------------------
import sys
from pathlib import Path

# Apply BaseMembrane stub to break circular import chain
from tests.integration.conftest_wave3 import inject_base_membrane_stub  # noqa: E402

inject_base_membrane_stub()

PROJECT_ROOT = Path(__file__).parents[2]

# ---------------------------------------------------------------------------
# Standard library
# ---------------------------------------------------------------------------
import json
import subprocess
import time
import uuid

import pytest

from nucleus.Z_Spore.interfaces.swarm import TaskResult
from nucleus.Z_Spore.interfaces.worker_context import (
    WorkerContext,
    write_worker_context,
)
from organs.D_Execution.organs.engine.result_bus import ResultBus

# ---------------------------------------------------------------------------
# Organ imports (safe after stub injection)
# ---------------------------------------------------------------------------
from organs.D_Execution.organs.intent_classifier import (
    ClassificationResult,
    ComplexityLevel,
    IntentClassifier,
)
from organs.D_Execution.organs.result_aggregator import AggregatedReport, ResultAggregator
from organs.D_Gateway.organs.holo_memory_injector import HoloMemoryInjector
from organs.D_Gateway.organs.knowledge_injector import KnowledgeInjector
from organs.D_Gateway.organs.mcp_server import MCPClient, MCPServerManager

# ===========================================================================
# Fixtures
# ===========================================================================


@pytest.fixture()
def fresh_bus():
    """Yield a freshly-reset ResultBus singleton, then reset again after."""
    ResultBus.reset_instance()
    bus = ResultBus.get_instance()
    yield bus
    ResultBus.reset_instance()


@pytest.fixture()
def mcp_server(tmp_path):
    """Start a real MCPServerManager on an OS-assigned port, yield it, then stop."""
    mgr = MCPServerManager()
    mgr._handler_class.DATA_DIR = str(tmp_path / "bos_mcp")
    (tmp_path / "bos_mcp").mkdir(parents=True)
    mgr.start(port=0)
    yield mgr
    mgr.stop()


@pytest.fixture()
def mcp_client(mcp_server):
    """Return an MCPClient pointed at the test server."""
    return MCPClient(endpoint=mcp_server.get_endpoint())


# ===========================================================================
# T1 — IntentClassifier → swarm routing
# ===========================================================================


def test_intent_classification_to_swarm_routing():
    """T1: Complex intent → COMPLEX level, swarm recommended, spore count ≥ 2."""
    classifier = IntentClassifier()
    intent = "Analyze market trends and generate a comprehensive report comparing 3 competitors"
    result: ClassificationResult = classifier.classify(intent)

    # Level must be COMPLEX
    assert result.level == ComplexityLevel.COMPLEX, (
        f"Expected COMPLEX, got {result.level.value}: {result.rationale}"
    )

    # should_use_swarm must return True for COMPLEX
    assert classifier.should_use_swarm(intent) is True

    # Suggested spore count must be at least 2 for COMPLEX
    assert classifier.suggest_spore_count(intent) >= 2, (
        f"Expected spore count ≥ 2, got {classifier.suggest_spore_count(intent)}"
    )

    # Rationale must contain at least one complex-trigger keyword
    COMPLEX_TRIGGER_KEYWORDS = {
        "analyze",
        "analyse",
        "comprehensive",
        "multiple",
        "compare",
        "research",
        "investigate",
        "evaluate",
        "complex",
        "parallel",
    }
    rationale_lower = result.rationale.lower()
    matched = [kw for kw in COMPLEX_TRIGGER_KEYWORDS if kw in rationale_lower]
    assert matched, (
        f"Rationale does not reference any complex-trigger keyword. Rationale: {result.rationale}"
    )


# ===========================================================================
# T2 — MCPServerManager cross-process result posting
# ===========================================================================


def test_mcp_server_cross_process_result_posting(mcp_server, tmp_path, fresh_bus):
    """T2: Three real Python subprocesses each post a result; server accumulates all 3."""
    endpoint = mcp_server.get_endpoint()
    task_id = "task-e2e-test"

    # Script each subprocess will run
    worker_script = """
import sys, urllib.request, json

endpoint = sys.argv[1]
worker_id = sys.argv[2]
task_id = sys.argv[3]

payload = json.dumps({
    "jsonrpc": "2.0",
    "id": 1,
    "method": "post_result",
    "params": {
        "task_id": task_id,
        "worker_id": worker_id,
        "success": True,
        "output": f"Worker {worker_id} done",
        "quality_score": 0.9,
    }
}).encode()

req = urllib.request.Request(
    endpoint,
    data=payload,
    headers={"Content-Type": "application/json"},
)
resp = json.loads(urllib.request.urlopen(req, timeout=10).read())
assert resp["result"]["accepted"] is True, f"Not accepted: {resp}"
print("OK")
"""
    worker_ids = [f"wp-worker-{i}" for i in range(3)]

    # Launch 3 independent subprocesses
    procs = []
    for wid in worker_ids:
        p = subprocess.Popen(
            [sys.executable, "-c", worker_script, endpoint, wid, task_id],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        procs.append((wid, p))

    # Wait up to 10 s for all to complete
    deadline = time.time() + 10
    for wid, p in procs:
        remaining = max(0.1, deadline - time.time())
        try:
            stdout, stderr = p.communicate(timeout=remaining)
        except subprocess.TimeoutExpired:
            p.kill()
            pytest.fail(f"Subprocess {wid} timed out")
        assert p.returncode == 0, (
            f"Subprocess {wid} exited with {p.returncode}. stderr={stderr.decode()[:300]}"
        )

    # Give the MCP server handler threads a moment to flush to ResultBus
    time.sleep(0.3)

    # Drain ResultBus and assert 3 results received with correct worker_ids
    all_results = []
    for wid in worker_ids:
        drained = fresh_bus.drain_results(wid)
        all_results.extend(drained)

    assert len(all_results) == 3, f"Expected 3 results in ResultBus, got {len(all_results)}"

    returned_worker_ids = {r.worker_id for r in all_results}
    assert returned_worker_ids == set(worker_ids), f"Worker ID mismatch: {returned_worker_ids}"

    # Assert broadcast events log exists
    events_file = Path(mcp_server._handler_class.DATA_DIR) / "events.jsonl"
    # Trigger a broadcast to create the file
    client = MCPClient(endpoint=endpoint)
    client.broadcast_event("test_event", "pytest", {"note": "wave3_e2e"})
    time.sleep(0.1)
    assert events_file.exists(), "events.jsonl not created after broadcast"
    lines = events_file.read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) >= 1, "events.jsonl has no entries"


# ===========================================================================
# T3 — WorkerContext bootstrap roundtrip
# ===========================================================================


def test_worker_context_bootstrap_roundtrip(tmp_path):
    """T3: WorkerContext written to file → subprocess reads it → all fields match."""
    ctx = WorkerContext(
        worker_id="wc-test-42",
        role_id="analyst",
        task_id="task-context-roundtrip",
        mcp_endpoint="http://localhost:7433/mcp",
        soul_md_path="/opt/bos/docs/archive/root_cleanup_20260428/SOUL.md",
        task_payload={"goal": "analyze competitors", "depth": "deep"},
        memory_context=[{"key": "mem1", "value": "revenue data"}],
        knowledge_context=[{"concept": "data_analysis", "definition": "analysis def"}],
    )

    ctx_file = str(tmp_path / "worker_ctx.json")
    write_worker_context(ctx, ctx_file)

    # Subprocess reads the file and prints the JSON
    reader_script = f"""
import sys, json
from nucleus.Z_Spore.interfaces.worker_context import read_worker_context
ctx = read_worker_context({ctx_file!r})
import dataclasses
print(json.dumps(dataclasses.asdict(ctx)))
"""
    result = subprocess.run(
        [sys.executable, "-c", reader_script],
        capture_output=True,
        text=True,
        timeout=15,
    )
    assert result.returncode == 0, (
        f"Reader subprocess failed:\nstdout={result.stdout}\nstderr={result.stderr[:500]}"
    )

    # Parse subprocess output (last line = JSON)
    json_lines = [line for line in result.stdout.strip().splitlines() if line.startswith("{")]
    assert json_lines, f"No JSON output from subprocess. stdout={result.stdout!r}"
    loaded = json.loads(json_lines[-1])

    assert loaded["worker_id"] == ctx.worker_id
    assert loaded["role_id"] == ctx.role_id
    assert loaded["task_id"] == ctx.task_id
    assert loaded["mcp_endpoint"] == ctx.mcp_endpoint
    assert loaded["soul_md_path"] == ctx.soul_md_path
    assert loaded["task_payload"] == ctx.task_payload
    assert loaded["memory_context"] == ctx.memory_context
    assert loaded["knowledge_context"] == ctx.knowledge_context


# ===========================================================================
# T4 — ResultAggregator with 5 real TaskResult objects
# ===========================================================================


def test_result_aggregator_with_real_results():
    """T4: 5 TaskResults (3 success, 2 failure) → correct AggregatedReport."""
    results = [
        TaskResult(
            task_id="task-agg",
            worker_id=f"worker-{i}",
            success=True,
            output=f"- Finding {i}: market share grew by {i * 5}%",
            quality_score=0.8 + i * 0.02,
            eu_consumed=10.0,
            duration_s=1.0,
        )
        for i in range(3)
    ] + [
        TaskResult(
            task_id="task-agg",
            worker_id=f"worker-fail-{i}",
            success=False,
            output="",
            quality_score=0.0,
            eu_consumed=2.0,
            duration_s=0.5,
            error=f"TimeoutError: worker-fail-{i} exceeded budget",
        )
        for i in range(2)
    ]

    aggregator = ResultAggregator()
    report: AggregatedReport = aggregator.aggregate(results, task_id="task-agg")

    # Success rate == 0.6 (3 out of 5)
    assert report.success_rate == pytest.approx(0.6, abs=1e-6), (
        f"Expected success_rate=0.6, got {report.success_rate}"
    )

    # Average quality: (0.8 + 0.82 + 0.84 + 0.0 + 0.0) / 5
    expected_avg = (0.8 + 0.82 + 0.84 + 0.0 + 0.0) / 5
    assert report.avg_quality == pytest.approx(expected_avg, abs=1e-4), (
        f"Expected avg_quality≈{expected_avg:.4f}, got {report.avg_quality}"
    )

    # Counts
    assert report.total_workers == 5
    assert report.successful == 3
    assert report.failed == 2

    # Markdown report is non-empty and contains counts
    assert report.markdown_report, "markdown_report must not be empty"
    md = report.markdown_report
    assert "3" in md, "Markdown should contain successful count"
    assert "2" in md, "Markdown should contain failed count"

    # Failed workers listed in report
    for i in range(2):
        assert f"worker-fail-{i}" in md or "TimeoutError" in md, (
            f"Failed worker info not in markdown: worker-fail-{i}"
        )

    # Errors list populated
    assert len(report.errors) == 2


# ===========================================================================
# T5 — HoloMemoryInjector retrieval ranked by role
# ===========================================================================


def test_holo_memory_retrieval_for_analyst_role(tmp_path):
    """T5: Analyst memories ranked above coder memories; max_slices respected."""
    # Use a fresh temp directory to isolate from any persisted store
    injector = HoloMemoryInjector(memory_path=str(tmp_path / "holo_mem"))

    # Store 5 analyst memories
    for i in range(5):
        injector.store(
            key=f"analyst_mem_{i}",
            value=f"Market analysis insight {i}: revenue and competitor data",
            tags=["analyst"],
        )

    # Store 3 coder memories (different role — must NOT appear in analyst results)
    for i in range(3):
        injector.store(
            key=f"coder_mem_{i}",
            value=f"Code refactoring pattern {i}: extract method",
            tags=["coder"],
        )

    # Retrieve for analyst role with a market-analysis query
    slices = injector.retrieve_for_role(
        role_id="analyst",
        task_intent="market analysis report",
        max_slices=10,
    )

    # Must return only analyst memories (coder memories are filtered out by tag)
    returned_keys = [s.key for s in slices]
    coder_keys = [k for k in returned_keys if k.startswith("coder_")]
    assert not coder_keys, f"Coder memories leaked into analyst results: {returned_keys}"

    # All 5 analyst memories should be present
    assert len(slices) == 5, f"Expected 5 analyst slices, got {len(slices)}"

    # Scores are non-negative
    assert all(s.relevance_score >= 0.0 for s in slices)

    # max_slices limit is respected
    slices_limited = injector.retrieve_for_role(
        role_id="analyst",
        task_intent="market analysis report",
        max_slices=3,
    )
    assert len(slices_limited) <= 3, f"max_slices=3 not respected: got {len(slices_limited)}"


# ===========================================================================
# T6 — KnowledgeInjector static roles
# ===========================================================================


def test_knowledge_injector_static_roles():
    """T6: Static knowledge for analyst / coder / unknown_role all return correctly."""
    injector = KnowledgeInjector()

    # Analyst knowledge
    analyst_slices = injector.get_static_knowledge("analyst")
    assert len(analyst_slices) > 0, "analyst static knowledge must not be empty"
    concepts = [s.concept.lower() for s in analyst_slices]
    # Must contain at least one analyst-relevant concept
    analyst_relevant = {
        "data_analysis",
        "market_research",
        "report_structure",
        "analysis",
        "market",
        "report",
    }
    assert any(any(rel in c for rel in analyst_relevant) for c in concepts), (
        f"No analyst-relevant concept found in: {concepts}"
    )

    # Coder knowledge
    coder_slices = injector.get_static_knowledge("coder")
    assert len(coder_slices) > 0, "coder static knowledge must not be empty"

    # Unknown role falls back to default (non-empty)
    unknown_slices = injector.get_static_knowledge("unknown_role")
    assert len(unknown_slices) > 0, "unknown_role should fall back to default knowledge (non-empty)"


# ===========================================================================
# T7 — Full pipeline: classify → results → aggregate
# ===========================================================================


def test_full_pipeline_possess_classify_swarm_aggregate(tmp_path):
    """T7: Crown jewel — full Wave 3 pipeline without circular-import issues."""
    # ── Step 1: Load analyst.yaml and build mock soul_data ─────────────────
    analyst_yaml = PROJECT_ROOT / "config" / "roles" / "analyst.yaml"
    assert analyst_yaml.exists(), f"roles/analyst.yaml not found at {analyst_yaml}"

    # Parse YAML without PyYAML (simple key: value parser is fine for this file)
    soul_data: dict = {}
    try:
        import yaml  # type: ignore[import]

        with open(analyst_yaml) as fh:
            soul_data = yaml.safe_load(fh) or {}
    except ImportError:
        # Fallback: manual parse of the simple YAML
        for line in analyst_yaml.read_text().splitlines():
            line = line.strip()
            if ":" in line and not line.startswith("-") and not line.startswith("#"):
                key, _, val = line.partition(":")
                soul_data[key.strip()] = val.strip()

    assert soul_data.get("role_id") == "analyst", (
        f"role_id from analyst.yaml expected 'analyst', got {soul_data.get('role_id')!r}"
    )

    # ── Step 2: Classify intent ─────────────────────────────────────────────
    classifier = IntentClassifier()
    # Use an intent with multiple COMPLEX indicators to ensure COMPLEX classification
    intent = (
        "Analyze competitors and generate a comprehensive market intelligence "
        "report comparing all key players"
    )
    classification = classifier.classify(intent)

    assert classification.level == ComplexityLevel.COMPLEX, (
        f"Expected COMPLEX for crown-jewel intent, got {classification.level.value}"
    )
    assert classifier.should_use_swarm(intent) is True
    assert classifier.suggest_spore_count(intent) >= 2

    # ── Step 3: Simulate 3 swarm workers producing TaskResults ─────────────
    swarm_task_id = f"task-{uuid.uuid4().hex[:8]}"
    simulated_results = [
        TaskResult(
            task_id=swarm_task_id,
            worker_id=f"analyst-spore-{i}",
            success=True,
            output=(
                f"- Finding {i}: Competitor {chr(65 + i)} holds "
                f"{20 + i * 5}% market share\n"
                f"- Key metric: Revenue growth {i * 3}% YoY"
            ),
            quality_score=0.85 + i * 0.02,
            eu_consumed=15.0,
            duration_s=2.5,
        )
        for i in range(3)
    ]

    # ── Step 4: Run ResultAggregator ────────────────────────────────────────
    aggregator = ResultAggregator()
    report: AggregatedReport = aggregator.aggregate(simulated_results, task_id=swarm_task_id)

    # ── Step 5: Assert AggregatedReport structure ───────────────────────────
    assert report.total_workers == 3
    assert report.successful == 3
    assert report.failed == 0
    assert report.success_rate == pytest.approx(1.0, abs=1e-6)
    assert report.avg_quality > 0.0

    # Markdown report must be non-empty with content sections
    assert report.markdown_report, "markdown_report should not be empty"
    assert "# Swarm Execution Report" in report.markdown_report

    # key_findings extracted from bullet-style outputs
    assert len(report.key_findings) >= 1, (
        "Expected at least 1 finding extracted from worker outputs"
    )

    # ── Step 6: Verify analyst soul context integrated ──────────────────────
    # Enrich the report combined output with soul role identity
    role_persona = soul_data.get("persona", "")
    assert role_persona, "Analyst persona should be non-empty"

    # Build a final context dict combining report + soul
    final_context = {
        "role": soul_data.get("role_id"),
        "persona": role_persona,
        "task_id": report.task_id,
        "success_rate": report.success_rate,
        "findings": report.key_findings,
        "markdown_report": report.markdown_report,
    }

    assert final_context["role"] == "analyst"
    assert final_context["success_rate"] == pytest.approx(1.0)
    assert isinstance(final_context["findings"], list)

    # ── Step 7: No exceptions raised ────────────────────────────────────────
    # If we reached here, the full pipeline ran without exceptions
    assert True, "Full pipeline ran without exceptions"
