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
# Test Trace Context Propagation ≡ Test
# 内涵 ≝ {Test, Trace, Context, Propagation}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestTraceContextPropagation)}
# 功能 ⊢ {Test_Trace, Trace_Context, Context_Init}
# =============================================================================


"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/AGENTS.md
Layer: L1
Summary: Unit tests for @traced decorator and TraceContext propagation across B-OS domains. [PB-2]
---

Tests cover:
- TraceContext creation, header serialisation/deserialisation
- TraceSpan timing and duration
- start_trace / get_current_trace / clear_trace ContextVar helpers
- @traced decorator (bare and with args), sync and async variants
- Span is added and finished on decorated functions
- Trace is created when none exists; ambient trace is reused when present
- TraceContext flows through a simulated multi-domain call chain
- WorkflowEngine trace_ctx parameter and phase() span injection
- AlertRouter.evaluate trace_ctx parameter
- EvolutionForge.evaluate_and_update_roster trace_ctx parameter
- traced_decorator available as nucleus.Z_Microkernel.organs.traced_decorator
"""

import asyncio
import time
import uuid
from pathlib import Path
from unittest.mock import MagicMock

import pytest

from nucleus.Z_Microkernel.organs.traced_decorator import traced

# ---------------------------------------------------------------------------
# Fixtures & helpers
# ---------------------------------------------------------------------------
from nucleus.Z_Spore.interfaces.trace_context import (
    TraceContext,
    TraceSpan,
    clear_trace,
    get_current_trace,
    start_trace,
)


def _fresh_trace(name: str = "test-root") -> TraceContext:
    """Create a fresh TraceContext (not bound to ContextVar)."""
    return TraceContext(trace_id=str(uuid.uuid4()), root_span=name)


def test_evolution_forge_source_avoids_direct_llm_provider_import():
    source = (
        Path(__file__).resolve().parents[2]
        / "organs"
        / "D-Genesis"
        / "organs"
        / "evolution_forge.py"
    ).read_text(encoding="utf-8")

    assert "from organs.D_Execution.organs.llm_provider import LLMProviderFactory" not in source
    assert "organs.D_Execution.organs.llm_provider" not in source
    assert "from organs.D_Execution.organs.llm.provider import LLMResponse" not in source


# ---------------------------------------------------------------------------
# 1. TraceContext — basic construction
# ---------------------------------------------------------------------------


def test_trace_context_has_trace_id():
    ctx = _fresh_trace()
    assert ctx.trace_id
    assert len(ctx.trace_id) > 8


def test_trace_context_root_span_set():
    ctx = _fresh_trace(name="my-root")
    assert ctx.root_span == "my-root"


def test_trace_context_starts_with_no_spans():
    ctx = _fresh_trace()
    assert ctx.spans == []


# ---------------------------------------------------------------------------
# 2. TraceSpan — timing
# ---------------------------------------------------------------------------


def test_trace_span_duration_zero_before_finish():
    span = TraceSpan(span_id="abc", name="s1", started_at=time.monotonic())
    assert span.duration_ms == 0.0


def test_trace_span_duration_positive_after_finish():
    span = TraceSpan(span_id="abc", name="s1", started_at=time.monotonic() - 0.05)
    span.ended_at = time.monotonic()
    assert span.duration_ms > 0


def test_trace_span_tags_stored():
    span = TraceSpan(span_id="abc", name="s1", started_at=time.monotonic(), tags={"domain": "D-X"})
    assert span.tags["domain"] == "D-X"


# ---------------------------------------------------------------------------
# 3. TraceContext — span management
# ---------------------------------------------------------------------------


def test_add_span_appends_to_spans_list():
    ctx = _fresh_trace()
    span = ctx.add_span("compute")
    assert len(ctx.spans) == 1
    assert ctx.spans[0] is span


def test_add_span_with_tags():
    ctx = _fresh_trace()
    span = ctx.add_span("compute", domain="D-Execution", endpoint="/run")
    assert span.tags["domain"] == "D-Execution"
    assert span.tags["endpoint"] == "/run"


def test_finish_span_sets_ended_at():
    ctx = _fresh_trace()
    span = ctx.add_span("s")
    assert span.ended_at is None
    ctx.finish_span(span)
    assert span.ended_at is not None
    assert span.duration_ms > 0


def test_multiple_spans_accumulated():
    ctx = _fresh_trace()
    ctx.add_span("a")
    ctx.add_span("b")
    ctx.add_span("c")
    assert len(ctx.spans) == 3
    assert {s.name for s in ctx.spans} == {"a", "b", "c"}


# ---------------------------------------------------------------------------
# 4. Header serialisation
# ---------------------------------------------------------------------------


def test_to_header_format():
    ctx = TraceContext(trace_id="abc123", root_span="my-root")
    assert ctx.to_header() == "abc123:my-root"


def test_from_header_round_trip():
    ctx = TraceContext(trace_id="tid-001", root_span="root-op")
    header = ctx.to_header()
    ctx2 = TraceContext.from_header(header)
    assert ctx2.trace_id == "tid-001"
    assert ctx2.root_span == "root-op"


def test_from_header_missing_colon():
    ctx = TraceContext.from_header("onlytraceid")
    assert ctx.trace_id == "onlytraceid"
    assert ctx.root_span == "unknown"


def test_from_header_preserves_colon_in_root():
    ctx = TraceContext.from_header("tid:D-Gateway./api/v1")
    assert ctx.trace_id == "tid"
    assert ctx.root_span == "D-Gateway./api/v1"


# ---------------------------------------------------------------------------
# 5. ContextVar helpers — start_trace / get_current_trace / clear_trace
# ---------------------------------------------------------------------------


def test_start_trace_sets_context_var():
    clear_trace()
    ctx = start_trace("test-trace")
    try:
        assert get_current_trace() is ctx
    finally:
        clear_trace()


def test_clear_trace_removes_context():
    start_trace("temp")
    clear_trace()
    assert get_current_trace() is None


def test_get_current_trace_none_by_default():
    clear_trace()
    assert get_current_trace() is None


def test_start_trace_returns_context_with_name():
    clear_trace()
    ctx = start_trace("my-op")
    try:
        assert ctx.root_span == "my-op"
    finally:
        clear_trace()


# ---------------------------------------------------------------------------
# 6. @traced decorator — sync functions
# ---------------------------------------------------------------------------


def test_traced_sync_returns_value():
    clear_trace()

    @traced(domain="D-Test")
    def add(a, b):
        return a + b

    assert add(2, 3) == 5


def test_traced_sync_creates_trace_when_none():
    clear_trace()
    captured: list[TraceContext] = []

    @traced(domain="D-Test")
    def inner():
        captured.append(get_current_trace())

    inner()
    # After the call, trace should be cleared
    assert get_current_trace() is None
    # Inside it should have been set
    assert len(captured) == 1
    assert captured[0] is not None


def test_traced_sync_reuses_ambient_trace():
    clear_trace()
    ambient = start_trace("ambient")
    captured: list[TraceContext] = []

    @traced(domain="D-Test")
    def inner():
        captured.append(get_current_trace())

    inner()
    # ambient should not be cleared by decorator (it didn't own it)
    assert get_current_trace() is ambient
    assert captured[0] is ambient
    clear_trace()


def test_traced_sync_adds_span():
    clear_trace()
    ctx = start_trace("root")

    @traced(domain="D-Test")
    def compute():
        return 42

    compute()
    assert len(ctx.spans) == 1
    assert ctx.spans[0].name == "compute"
    assert ctx.spans[0].ended_at is not None
    clear_trace()


def test_traced_bare_form_works_on_sync():
    clear_trace()

    @traced
    def plain():
        return "ok"

    assert plain() == "ok"


def test_traced_sync_span_has_domain_tag():
    clear_trace()
    ctx = start_trace("root")

    @traced(domain="D-Monitoring")
    def fire_alert():
        pass

    fire_alert()
    assert ctx.spans[0].tags.get("domain") == "D-Monitoring"
    clear_trace()


def test_traced_sync_propagates_exception():
    clear_trace()

    @traced(domain="D-Test")
    def boom():
        raise ValueError("boom")

    with pytest.raises(ValueError, match="boom"):
        boom()
    assert get_current_trace() is None  # trace cleaned up


# ---------------------------------------------------------------------------
# 7. @traced decorator — async functions
# ---------------------------------------------------------------------------


def test_traced_async_returns_value():
    clear_trace()

    @traced(domain="D-Test")
    async def afunc():
        return 99

    result = asyncio.run(afunc())
    assert result == 99


def test_traced_async_creates_trace_when_none():
    clear_trace()
    captured: list = []

    @traced(domain="D-Test")
    async def inner():
        captured.append(get_current_trace())

    asyncio.run(inner())
    assert get_current_trace() is None
    assert captured[0] is not None


def test_traced_async_adds_span():
    clear_trace()
    ctx = start_trace("async-root")

    @traced(domain="D-Gateway")
    async def handle():
        return "done"

    asyncio.run(handle())
    assert any(s.name == "handle" for s in ctx.spans)
    finished = [s for s in ctx.spans if s.name == "handle"][0]
    assert finished.ended_at is not None
    clear_trace()


def test_traced_async_bare_form():
    clear_trace()

    @traced
    async def afunc():
        return "bare"

    result = asyncio.run(afunc())
    assert result == "bare"


def test_traced_async_exception_cleaned_up():
    clear_trace()

    @traced(domain="D-Test")
    async def fail():
        raise RuntimeError("async boom")

    with pytest.raises(RuntimeError):
        asyncio.run(fail())
    assert get_current_trace() is None


# ---------------------------------------------------------------------------
# 8. Simulated multi-domain call chain
# ---------------------------------------------------------------------------


def test_trace_flows_through_call_chain():
    """Simulate: Gateway → Governance → Monitoring span chain."""
    clear_trace()
    root_ctx = start_trace("gateway.request")

    @traced(domain="D-Gateway")
    def handle_request():
        # calls into governance
        trigger_workflow()

    @traced(domain="D-Governance")
    def trigger_workflow():
        # calls into monitoring
        fire_alert()

    @traced(domain="D-Monitoring")
    def fire_alert():
        pass

    handle_request()

    names = [s.name for s in root_ctx.spans]
    assert "handle_request" in names
    assert "trigger_workflow" in names
    assert "fire_alert" in names
    # All spans finished
    assert all(s.ended_at is not None for s in root_ctx.spans)
    clear_trace()


def test_trace_ids_consistent_in_chain():
    clear_trace()
    root_ctx = start_trace("chain-test")
    seen_trace_ids: list[str] = []

    @traced(domain="D-A")
    def step_a():
        seen_trace_ids.append(get_current_trace().trace_id)
        step_b()

    @traced(domain="D-B")
    def step_b():
        seen_trace_ids.append(get_current_trace().trace_id)

    step_a()
    assert all(tid == root_ctx.trace_id for tid in seen_trace_ids)
    clear_trace()


# ---------------------------------------------------------------------------
# 9. WorkflowEngine TraceContext integration (mocked I/O)
# ---------------------------------------------------------------------------


def test_workflow_engine_accepts_trace_ctx():
    from organs.D_Governance.organs.workflow_engine import WorkflowEngine

    clear_trace()
    ctx = _fresh_trace("workflow-test")
    engine = WorkflowEngine("test-workflow", trace_ctx=ctx)
    assert engine.trace_ctx is ctx


def test_workflow_engine_uses_ambient_trace_when_none_given():
    from organs.D_Governance.organs.workflow_engine import WorkflowEngine

    clear_trace()
    ambient = start_trace("ambient-workflow")
    try:
        engine = WorkflowEngine("wf")
        assert engine.trace_ctx is ambient
    finally:
        clear_trace()


def test_workflow_phase_adds_span():
    from organs.D_Governance.organs.workflow_engine import WorkflowEngine, WorkflowPhase

    clear_trace()
    ctx = _fresh_trace("phase-test")
    engine = WorkflowEngine("wf2", trace_ctx=ctx)

    with engine.phase(WorkflowPhase.OBSERVE):
        pass

    assert any("observe" in s.name for s in ctx.spans)
    finished = [s for s in ctx.spans if "observe" in s.name][0]
    assert finished.ended_at is not None


# ---------------------------------------------------------------------------
# 10. AlertRouter TraceContext integration (mocked SQLite)
# ---------------------------------------------------------------------------


def test_alert_router_evaluate_accepts_trace_ctx(tmp_path):
    from organs.D_Monitoring.organs.alert_router import AlertRouter
    from organs.D_Monitoring.organs.metrics_collector import MetricStats
    from organs.D_Monitoring.organs.slo_recorder import SLOStatus

    router = AlertRouter(db_path=str(tmp_path / "alerts.db"))
    import time as _time

    stats = MetricStats(
        endpoint="test-ep",
        p50_ms=10.0,
        p95_ms=20.0,
        p99_ms=30.0,
        success_rate=1.0,
        sample_count=5,
        window_start=_time.time(),
    )
    slo = SLOStatus(
        endpoint="test-ep",
        p95_ms=20.0,
        availability=1.0,
        sample_count=5,
        p95_ok=True,
        availability_ok=True,
        slo_ok=True,
    )
    ctx = _fresh_trace("alert-test")

    alerts = router.evaluate(stats, slo, trace_ctx=ctx)
    assert isinstance(alerts, list)
    # A span should have been added and finished
    assert any("alert_router" in s.name for s in ctx.spans)


# ---------------------------------------------------------------------------
# 11. EvolutionForge.evaluate_and_update_roster trace_ctx (mocked queue)
# ---------------------------------------------------------------------------


def test_evolution_forge_evaluate_accepts_trace_ctx():
    from organs.D_Genesis.organs.evolution_forge import EvolutionForge

    forge = EvolutionForge.__new__(EvolutionForge)
    # Mock the writer_queue so we don't need SQLite
    forge.writer_queue = MagicMock()

    ctx = _fresh_trace("genesis-test")
    forge.evaluate_and_update_roster(
        msg_id="msg-001",
        source="@Forge",
        content="def compute(): pass",
        consumed_eu=2.0,
        trace_ctx=ctx,
    )

    forge.writer_queue.submit.assert_called_once()
    assert any("evolution" in s.name for s in ctx.spans)
    assert ctx.spans[0].ended_at is not None


def test_evolution_forge_calculate_roi_avoids_async_provider_warnings():
    import gc
    import warnings

    from organs.D_Genesis.organs.evolution_forge import EvolutionForge

    class AsyncOnlyLLM:
        async def generate(self, prompt: str):
            return type("Response", (), {"text": "99.0"})()

    forge = EvolutionForge.__new__(EvolutionForge)
    forge._create_llm = lambda provider_name="ollama": AsyncOnlyLLM()

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        roi = forge._calculate_roi("def compute(): pass", consumed_eu=2.0)
        gc.collect()

    # With the asyncio bridge, coroutine is properly awaited → real ROI (99.0 / 2.0 = 49.5)
    assert roi == 49.5
    assert not any("was never awaited" in str(w.message) for w in caught)
