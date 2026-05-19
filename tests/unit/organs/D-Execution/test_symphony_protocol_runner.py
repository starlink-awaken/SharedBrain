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
# Test Symphony Protocol Runner ≡ Test
# 内涵 ≝ {Test, Symphony, Protocol, Runner}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestSymphonyProtocolRunner)}
# 功能 ⊢ {Test_Symphony, Symphony_Protocol, Protocol_Init}
# =============================================================================

import asyncio
import sys
import types
from types import SimpleNamespace

import pytest

from organs.D_Execution.organs.agent_orchestrator import ArterialOrchestrator
from organs.D_Execution.organs.symphony_protocol_runner import SymphonyProtocolRunner


def test_orchestrator_builds_cached_symphony_runner() -> None:
    orchestrator = ArterialOrchestrator.__new__(ArterialOrchestrator)

    first = orchestrator._get_symphony_runner()
    second = orchestrator._get_symphony_runner()

    assert first is second
    assert first._orchestrator is orchestrator


def _install_router(monkeypatch: pytest.MonkeyPatch, call):
    router_module = types.ModuleType("nucleus.Z_Microkernel.organs.uri_router")
    router_module.Router = type("Router", (), {"call": staticmethod(call)})
    monkeypatch.setitem(sys.modules, "nucleus.Z_Microkernel.organs.uri_router", router_module)


@pytest.mark.asyncio
async def test_master_approve_returns_false_on_router_timeout(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    async def call(_uri: str, _payload=None):
        raise TimeoutError("approval transport timeout")

    _install_router(monkeypatch, call)
    orchestrator = SimpleNamespace(_master_worker="MASTER-1")
    runner = SymphonyProtocolRunner(orchestrator)

    assert await runner.master_approve("Anchoring", "vision-1") is False


@pytest.mark.asyncio
async def test_master_approve_propagates_router_cancellation(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    async def call(_uri: str, _payload=None):
        raise asyncio.CancelledError()

    _install_router(monkeypatch, call)
    orchestrator = SimpleNamespace(_master_worker="MASTER-1")
    runner = SymphonyProtocolRunner(orchestrator)

    with pytest.raises(asyncio.CancelledError):
        await runner.master_approve("Anchoring", "vision-1")


@pytest.mark.asyncio
async def test_execute_stops_before_checkpoint_when_master_approval_times_out(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    phase_calls: list[str] = []
    checkpoints: list[tuple[str, str, dict]] = []
    record = SimpleNamespace(
        metadata={"current_phase": "ANCHORING", "context_snapshot": {"seed": "ctx"}},
        intent="Ship bounded fix",
    )

    async def call(uri: str, _payload=None):
        if uri == "bos://genesis/ego/sense":
            return {"status": "noop"}
        if uri == "bos://agent/MASTER-1/review":
            raise TimeoutError("approval transport timeout")
        raise AssertionError(f"unexpected uri: {uri}")

    _install_router(monkeypatch, call)

    async def inject_harvest(_vision_id: str, _intent: str, context: dict) -> dict:
        return context

    async def phase_anchoring(_vision_id: str) -> None:
        phase_calls.append("ANCHORING")

    async def fail_if_called(_vision_id: str) -> None:
        raise AssertionError("later phases must not run after approval timeout")

    orchestrator = SimpleNamespace(
        _master_worker=None,
        _store=SimpleNamespace(get=lambda vision_id: record if vision_id == "vision-1" else None),
        _inject_harvest_knowledge=inject_harvest,
        _recruit_symphony_master=lambda _vision_id: "MASTER-1",
        _phase_anchoring=phase_anchoring,
        _phase_scaffolding=fail_if_called,
        _phase_implementation=fail_if_called,
        _phase_polishing=fail_if_called,
        checkpoint_vision=lambda vision_id, phase, context: checkpoints.append(
            (vision_id, phase, context)
        ),
        _arena=None,
        _evolver=None,
    )
    runner = SymphonyProtocolRunner(orchestrator)
    orchestrator._master_approve = runner.master_approve

    await runner.execute("vision-1")

    assert phase_calls == ["ANCHORING"]
    assert checkpoints == []
