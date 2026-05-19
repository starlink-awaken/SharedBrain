from __future__ import annotations

"""
---
Type: test
Status: active
Layer: D-Execution
Summary: Contract regression tests for lifecycle call dispatcher parameter validation.
Owner: SharedBrain
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""

import math

import pytest

from nucleus.Z_Spore.interfaces.swarm import WorkerBundle, WorkerState
from organs.D_Execution.organs.engine.lifecycle.call_dispatcher import CallDispatcher


class _FailIfCalledManager:
    def __init__(self) -> None:
        self.spawn_calls = 0
        self.reap_calls = 0
        self.update_calls = 0
        self.governance_calls = 0

    def spawn(
        self,
        capability: str,
        eu_budget: float,
        task_prompt: str,
        *,
        cost_class: object = None,
    ) -> object:
        self.spawn_calls += 1
        raise AssertionError("spawn should not be called in this test")

    def reap_by_id(self, worker_id: str, reason: str = "api_request") -> WorkerBundle:
        self.reap_calls += 1
        raise AssertionError("reap_by_id should not be called for invalid worker_id")

    def update_state(self, worker_id: str, new_state: WorkerState) -> None:
        self.update_calls += 1
        raise AssertionError("update_state should not be called for invalid worker_id")

    def apply_governance_action(
        self,
        worker_id: str,
        *,
        action: str,
        actor_id: str,
        reason: str,
    ) -> dict[str, str]:
        self.governance_calls += 1
        raise AssertionError(
            "apply_governance_action should not be called for invalid contract fields"
        )

    def list_active(self) -> list[object]:
        return []


def test_reap_rejects_none_worker_id_before_manager_call() -> None:
    manager = _FailIfCalledManager()
    dispatcher = CallDispatcher(manager)

    result = dispatcher.dispatch("reap", {"worker_id": None})

    assert result["status"] == "error"
    assert result["message"] == "Invalid worker_id"
    assert manager.reap_calls == 0


def test_dispatch_rejects_non_mapping_params_payload() -> None:
    manager = _FailIfCalledManager()
    dispatcher = CallDispatcher(manager)

    result = dispatcher.dispatch("reap", "bad-payload")  # type: ignore[arg-type]

    assert result["status"] == "error"
    assert result["message"] == "Invalid params"
    assert manager.reap_calls == 0


def test_spawn_rejects_none_capability_before_manager_call() -> None:
    manager = _FailIfCalledManager()
    dispatcher = CallDispatcher(manager)

    result = dispatcher.dispatch(
        "spawn",
        {"capability": None, "eu_budget": 1.0, "task_prompt": "do work"},
    )

    assert result["status"] == "error"
    assert result["message"] == "Invalid capability"
    assert manager.spawn_calls == 0


def test_spawn_rejects_whitespace_only_capability_before_manager_call() -> None:
    manager = _FailIfCalledManager()
    dispatcher = CallDispatcher(manager)

    result = dispatcher.dispatch(
        "spawn",
        {"capability": "   ", "eu_budget": 1.0, "task_prompt": "do work"},
    )

    assert result["status"] == "error"
    assert result["message"] == "Invalid capability"
    assert manager.spawn_calls == 0


def test_spawn_rejects_non_numeric_eu_budget_before_manager_call() -> None:
    manager = _FailIfCalledManager()
    dispatcher = CallDispatcher(manager)

    result = dispatcher.dispatch(
        "spawn",
        {"capability": "worker", "eu_budget": object(), "task_prompt": "do work"},
    )

    assert result["status"] == "error"
    assert result["message"] == "Invalid eu_budget"
    assert manager.spawn_calls == 0


def test_spawn_rejects_boolean_eu_budget_before_manager_call() -> None:
    manager = _FailIfCalledManager()
    dispatcher = CallDispatcher(manager)

    result = dispatcher.dispatch(
        "spawn",
        {"capability": "worker", "eu_budget": True, "task_prompt": "do work"},
    )

    assert result["status"] == "error"
    assert result["message"] == "Invalid eu_budget"
    assert manager.spawn_calls == 0


@pytest.mark.parametrize("eu_budget", [math.nan, math.inf, -1.0, 0.0])
def test_spawn_rejects_non_finite_or_non_positive_eu_budget(
    eu_budget: float,
) -> None:
    manager = _FailIfCalledManager()
    dispatcher = CallDispatcher(manager)

    result = dispatcher.dispatch(
        "spawn",
        {"capability": "worker", "eu_budget": eu_budget, "task_prompt": "do work"},
    )

    assert result["status"] == "error"
    assert result["message"] == "Invalid eu_budget"
    assert manager.spawn_calls == 0


def test_update_state_rejects_none_worker_id_before_manager_call() -> None:
    manager = _FailIfCalledManager()
    dispatcher = CallDispatcher(manager)

    result = dispatcher.dispatch(
        "update_state",
        {"worker_id": None, "new_state": WorkerState.ACTIVE.value},
    )

    assert result["status"] == "error"
    assert result["message"] == "Invalid worker_id"
    assert manager.update_calls == 0


def test_governance_action_rejects_none_worker_id_before_manager_call() -> None:
    manager = _FailIfCalledManager()
    dispatcher = CallDispatcher(manager)

    result = dispatcher.dispatch(
        "governance_action",
        {"worker_id": None, "action": "freeze", "actor_id": "gov", "reason": "policy"},
    )

    assert result["status"] == "error"
    assert result["message"] == "Invalid worker_id"
    assert manager.governance_calls == 0


def test_governance_action_rejects_unknown_action_before_manager_call() -> None:
    manager = _FailIfCalledManager()
    dispatcher = CallDispatcher(manager)

    result = dispatcher.dispatch(
        "governance_action",
        {
            "worker_id": "worker-1",
            "action": "unknown_action",
            "actor_id": "gov",
            "reason": "policy",
        },
    )

    assert result["status"] == "error"
    assert result["message"] == "Invalid action"
    assert manager.governance_calls == 0
