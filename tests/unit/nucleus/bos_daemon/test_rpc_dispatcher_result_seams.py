from __future__ import annotations

"""
# ---
# Type: Test
# Status: ACTIVE
# Version: 1.0.0
# Authority: nucleus/Z-Microkernel/infrastructure/bos_daemon/AGENTS.md
# Layer: tests/unit
# Domain: nucleus/bos_daemon
# ---
"""

import ast
from pathlib import Path

import pytest

from nucleus.Z_Microkernel.infrastructure.bos_daemon.rpc_dispatch_result import (
    finalize_dispatch_result,
)

ROOT = Path(__file__).resolve().parents[4]
RPC_DISPATCHER_PATH = (
    ROOT / "nucleus" / "Z-Microkernel" / "infrastructure" / "bos_daemon" / "rpc_dispatcher.py"
)


def _dispatch_rpc_call_names() -> set[str]:
    module = ast.parse(RPC_DISPATCHER_PATH.read_text(encoding="utf-8"))
    dispatch_fn = next(
        node
        for node in module.body
        if isinstance(node, ast.AsyncFunctionDef) and node.name == "_dispatch_rpc"
    )
    return {
        node.func.id
        for node in ast.walk(dispatch_fn)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
    }


def test_dispatch_result_handling_lives_in_helper_seam() -> None:
    call_names = _dispatch_rpc_call_names()

    assert "finalize_dispatch_result" in call_names
    assert "is_execution_fallback_candidate" not in call_names
    assert "_annotate_execution_fallback" not in call_names
    assert "_execution_fallback_unavailable_error" not in call_names
    assert "stage_router_approval_proposal" not in call_names


@pytest.mark.asyncio
async def test_finalize_dispatch_result_annotates_allowlisted_fallback() -> None:
    staged: list[tuple[str, dict[str, object], dict[str, object]]] = []

    async def _fallback(uri: str, params: dict[str, object]) -> dict[str, object] | None:
        assert uri == "bos://execution/swarm/governance_action"
        assert params["worker_id"] == "worker-1"
        return {
            "status": "success",
            "data": {"worker_id": "worker-1", "governance_status": "FROZEN"},
        }

    def _stage(uri: str, params: dict[str, object], approval_result: dict[str, object]) -> None:
        staged.append((uri, params, approval_result))

    result, dispatch_path, dispatch_outcome = await finalize_dispatch_result(
        uri="bos://execution/swarm/governance_action",
        params={"worker_id": "worker-1"},
        dispatch_result={
            "status": "error",
            "code": "uri_unresolved",
            "message": "Resource 'swarm' not found",
            "detail": {
                "reason": "route_unresolved",
                "uri": "bos://execution/swarm/governance_action",
                "domain": "execution",
                "resource": "swarm",
                "action": "governance_action",
            },
        },
        fallback_execution_dispatch=_fallback,
        stage_router_approval_proposal=_stage,
        log_warning=lambda *_: None,
        error_response=lambda code, message, **kwargs: {
            "status": "error",
            "code": code,
            "message": message,
            **kwargs,
        },
    )

    assert dispatch_path == "execution_coordinator_fallback"
    assert dispatch_outcome == "success"
    assert result == {
        "status": "success",
        "data": {"worker_id": "worker-1", "governance_status": "FROZEN"},
        "meta": {"dispatch_path": "execution_coordinator_fallback"},
    }
    assert staged == []


@pytest.mark.asyncio
async def test_finalize_dispatch_result_stages_approval_required_payload() -> None:
    staged: list[tuple[str, dict[str, object], dict[str, object]]] = []

    async def _fallback(uri: str, params: dict[str, object]) -> dict[str, object] | None:
        raise AssertionError(f"unexpected fallback for {uri} {params}")

    def _stage(uri: str, params: dict[str, object], approval_result: dict[str, object]) -> None:
        staged.append((uri, params, approval_result))

    approval_result = {
        "status": "approval_required",
        "proposal_id": "proposal-1",
        "approval_type": "governance",
    }

    result, dispatch_path, dispatch_outcome = await finalize_dispatch_result(
        uri="bos://hive/federate/init_round",
        params={"participant_twin_ids": ["family-alpha"]},
        dispatch_result=approval_result,
        fallback_execution_dispatch=_fallback,
        stage_router_approval_proposal=_stage,
        log_warning=lambda *_: None,
        error_response=lambda code, message, **kwargs: {
            "status": "error",
            "code": code,
            "message": message,
            **kwargs,
        },
    )

    assert dispatch_path == "router"
    assert dispatch_outcome == "approval_required"
    assert result == approval_result
    assert staged == [
        (
            "bos://hive/federate/init_round",
            {"participant_twin_ids": ["family-alpha"]},
            approval_result,
        )
    ]
