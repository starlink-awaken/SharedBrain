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
# Test Worker Hatch Gatekeeper ≡ Test
# 内涵 ≝ {Test, Worker, Hatch, Gatekeeper}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestWorkerHatchGatekeeper)}
# 功能 ⊢ {Test_Worker, Worker_Hatch, Hatch_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: test
# status: active
# ---

from threading import RLock
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from nucleus.Z_Spore.interfaces.swarm import WorkerHandle, WorkerState
from organs.D_Execution.organs.engine.worker_hatch_gatekeeper import (
    WorkerHatchGatekeeper,
)


def _make_handle(
    worker_id: str,
    *,
    spore_id: str = "test-spore",
    state: WorkerState = WorkerState.ACTIVE,
) -> WorkerHandle:
    return WorkerHandle(
        worker_id=worker_id,
        spore_id=spore_id,
        pid=7777,
        state=state,
        eu_budget=100.0,
        eu_consumed=0.0,
        capabilities=["test.capability.*"],
        process=None,
    )


def test_enforce_hatch_gates_rejects_when_max_instances_reached() -> None:
    workers = {
        "w1": _make_handle("w1", state=WorkerState.ACTIVE),
        "w2": _make_handle("w2", state=WorkerState.HATCHING),
        "w3": _make_handle("w3", state=WorkerState.REAPED),
        "w4": _make_handle("w4", spore_id="other-spore", state=WorkerState.ACTIVE),
    }
    load_router = MagicMock()

    with pytest.raises(RuntimeError, match="Max instances \\(2\\) reached"):
        WorkerHatchGatekeeper().enforce_hatch_gates(
            spore_id="test-spore",
            spore_config={"id": "test-spore", "max_instances": 2},
            workers=workers,
            lock=RLock(),
            load_approval_router=load_router,
            logger=MagicMock(),
        )

    load_router.assert_not_called()


def test_enforce_hatch_gates_raises_permission_error_when_approval_denied() -> None:
    result = SimpleNamespace(approved=False, reason="policy denied", request_id="req-1")
    module = SimpleNamespace(
        ApprovalRouter=lambda: SimpleNamespace(request_approval=lambda **kwargs: result)
    )

    with pytest.raises(PermissionError, match="policy denied"):
        WorkerHatchGatekeeper().enforce_hatch_gates(
            spore_id="test-spore",
            spore_config={"id": "test-spore", "requires_approval": True},
            workers={},
            lock=RLock(),
            load_approval_router=lambda: module,
            logger=MagicMock(),
        )


def test_enforce_hatch_gates_logs_granted_approval() -> None:
    result = SimpleNamespace(approved=True, reason="", request_id="req-9")
    request_approval = MagicMock(return_value=result)
    module = SimpleNamespace(ApprovalRouter=lambda: SimpleNamespace(request_approval=request_approval))
    logger = MagicMock()

    WorkerHatchGatekeeper().enforce_hatch_gates(
        spore_id="test-spore",
        spore_config={"id": "test-spore", "requires_approval": True},
        workers={},
        lock=RLock(),
        load_approval_router=lambda: module,
        logger=logger,
    )

    request_approval.assert_called_once_with(
        task_id="test-spore",
        plan={"id": "test-spore", "requires_approval": True},
        requester="SwarmLifecycleManager",
    )
    logger.info.assert_called_once_with(
        "[SwarmLifecycleManager] Approval granted for spore='%s' req_id='%s'",
        "test-spore",
        "req-9",
    )


def test_enforce_hatch_gates_skips_when_router_unavailable() -> None:
    logger = MagicMock()

    WorkerHatchGatekeeper().enforce_hatch_gates(
        spore_id="test-spore",
        spore_config={"id": "test-spore", "requires_approval": True},
        workers={},
        lock=RLock(),
        load_approval_router=lambda: (_ for _ in ()).throw(ImportError("missing router")),
        logger=logger,
    )

    logger.debug.assert_called_once()
