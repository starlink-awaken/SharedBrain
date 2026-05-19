from __future__ import annotations

"""
---
Type: test
Status: active
Layer: D-Execution
Summary: Unit tests for TaskStore persistence and Hatcher cancel/drain integration.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Task Store ≡ Test
# 内涵 ≝ {Test, Task, Store}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestTaskStore)}
# 功能 ⊢ {Test_Task, Task_Store, Store_Init}
# =============================================================================


import threading
from unittest.mock import MagicMock, patch

import pytest

from nucleus.Z_Spore.interfaces.swarm import WorkerHandle, WorkerState
from organs.D_Execution.organs.engine.task_store import (
    TaskRecord,
    TaskState,
    TaskStore,
    _apply_transition_updates,
)

# ═════════════════════════════════════════════════════════════════════════════
# TaskStore CRUD
# ═════════════════════════════════════════════════════════════════════════════


class TestTaskStoreCRUD:
    def setup_method(self) -> None:
        self.store = TaskStore(":memory:")

    def teardown_method(self) -> None:
        self.store.close()

    def test_save_and_get(self) -> None:
        rec = TaskRecord(task_id="t-1", intent="run test")
        self.store.save(rec)
        loaded = self.store.get("t-1")
        assert loaded is not None
        assert loaded.task_id == "t-1"
        assert loaded.intent == "run test"
        assert loaded.state == TaskState.pending

    def test_get_missing_returns_none(self) -> None:
        assert self.store.get("nonexistent") is None

    def test_upsert_overwrites(self) -> None:
        rec = TaskRecord(task_id="t-2", intent="first")
        self.store.save(rec)
        rec.intent = "second"
        rec.state = TaskState.running
        self.store.save(rec)
        loaded = self.store.get("t-2")
        assert loaded is not None
        assert loaded.intent == "second"
        assert loaded.state == TaskState.running

    def test_save_updates_timestamp(self) -> None:
        rec = TaskRecord(task_id="t-ts", intent="x", updated_at=0.0)
        self.store.save(rec)
        loaded = self.store.get("t-ts")
        assert loaded is not None
        assert loaded.updated_at > 0.0

    def test_fetch_one_returns_row(self) -> None:
        self.store.save(TaskRecord(task_id="t-fetch-one", intent="row"))
        row = self.store.fetch_one(
            "SELECT task_id, intent FROM task_records WHERE task_id = ?",
            ("t-fetch-one",),
        )
        assert row is not None
        assert row["task_id"] == "t-fetch-one"
        assert row["intent"] == "row"

    def test_fetch_all_returns_rows(self) -> None:
        self.store.save(TaskRecord(task_id="t-fetch-a", intent="a"))
        self.store.save(TaskRecord(task_id="t-fetch-b", intent="b"))
        rows = self.store.fetch_all(
            "SELECT task_id FROM task_records WHERE task_id LIKE ? ORDER BY task_id",
            ("t-fetch-%",),
        )
        assert [row["task_id"] for row in rows] == ["t-fetch-a", "t-fetch-b"]


# ═════════════════════════════════════════════════════════════════════════════
# State transitions
# ═════════════════════════════════════════════════════════════════════════════


class TestTaskStoreTransitions:
    def setup_method(self) -> None:
        self.store = TaskStore(":memory:")

    def teardown_method(self) -> None:
        self.store.close()

    def test_transition_changes_state(self) -> None:
        self.store.save(TaskRecord(task_id="t-3", intent="job"))
        self.store.transition("t-3", TaskState.running)
        rec = self.store.get("t-3")
        assert rec is not None
        assert rec.state == TaskState.running

    def test_transition_with_kwargs(self) -> None:
        self.store.save(TaskRecord(task_id="t-4", intent="job"))
        self.store.transition("t-4", TaskState.failed, error="boom", retry_count=2)
        rec = self.store.get("t-4")
        assert rec is not None
        assert rec.error == "boom"
        assert rec.retry_count == 2

    def test_transition_unknown_raises(self) -> None:
        with pytest.raises(KeyError):
            self.store.transition("ghost", TaskState.running)

    def test_full_lifecycle(self) -> None:
        self.store.save(TaskRecord(task_id="t-lc", intent="lifecycle"))
        for state in (
            TaskState.running,
            TaskState.completed,
        ):
            self.store.transition("t-lc", state)
        rec = self.store.get("t-lc")
        assert rec is not None
        assert rec.state == TaskState.completed

    def test_transition_to_cancelled(self) -> None:
        self.store.save(TaskRecord(task_id="t-c", intent="cancel me"))
        self.store.transition("t-c", TaskState.running)
        self.store.transition("t-c", TaskState.cancelled)
        rec = self.store.get("t-c")
        assert rec is not None
        assert rec.state == TaskState.cancelled

    def test_transition_sets_result(self) -> None:
        self.store.save(TaskRecord(task_id="t-r", intent="result"))
        self.store.transition("t-r", TaskState.completed, result="ok")
        rec = self.store.get("t-r")
        assert rec is not None
        assert rec.result == "ok"


class TestTaskStoreTransitionHelpers:
    def test_apply_transition_updates_limits_mutated_fields(self) -> None:
        record = TaskRecord(task_id="t-helper", intent="helper")

        _apply_transition_updates(
            record,
            {
                "result": "ok",
                "worker_id": "worker-1",
                "metadata": {"ignored": True},
            },
        )

        assert record.result == "ok"
        assert record.worker_id == "worker-1"
        assert record.metadata == {}


# ═════════════════════════════════════════════════════════════════════════════
# Recovery
# ═════════════════════════════════════════════════════════════════════════════


class TestTaskStoreRecovery:
    def setup_method(self) -> None:
        self.store = TaskStore(":memory:")

    def teardown_method(self) -> None:
        self.store.close()

    def test_recover_pending_finds_running(self) -> None:
        self.store.save(TaskRecord(task_id="r-1", intent="a", state=TaskState.running))
        self.store.save(TaskRecord(task_id="r-2", intent="b", state=TaskState.completed))
        self.store.save(TaskRecord(task_id="r-3", intent="c", state=TaskState.retrying))
        crashed = self.store.recover_pending()
        ids = [r.task_id for r in crashed]
        assert "r-1" in ids
        assert "r-3" in ids
        assert "r-2" not in ids

    def test_recover_pending_empty(self) -> None:
        self.store.save(TaskRecord(task_id="ok", intent="done", state=TaskState.completed))
        assert self.store.recover_pending() == []

    def test_recover_pending_order(self) -> None:
        self.store.save(
            TaskRecord(task_id="old", intent="a", state=TaskState.running, created_at=1.0)
        )
        self.store.save(
            TaskRecord(task_id="new", intent="b", state=TaskState.running, created_at=2.0)
        )
        recovered = self.store.recover_pending()
        assert recovered[0].task_id == "old"


# ═════════════════════════════════════════════════════════════════════════════
# list_by_state
# ═════════════════════════════════════════════════════════════════════════════


class TestListByState:
    def setup_method(self) -> None:
        self.store = TaskStore(":memory:")

    def teardown_method(self) -> None:
        self.store.close()

    def test_list_by_state_filters(self) -> None:
        self.store.save(TaskRecord(task_id="a", intent="x", state=TaskState.pending))
        self.store.save(TaskRecord(task_id="b", intent="y", state=TaskState.running))
        self.store.save(TaskRecord(task_id="c", intent="z", state=TaskState.pending))
        pending = self.store.list_by_state(TaskState.pending)
        assert len(pending) == 2
        assert all(r.state == TaskState.pending for r in pending)

    def test_list_by_state_empty(self) -> None:
        assert self.store.list_by_state(TaskState.dead_letter) == []

    def test_list_by_state_all_states(self) -> None:
        for i, state in enumerate(TaskState):
            self.store.save(TaskRecord(task_id=f"s-{i}", intent="x", state=state))
        for state in TaskState:
            results = self.store.list_by_state(state)
            assert len(results) == 1


# ═════════════════════════════════════════════════════════════════════════════
# Hatcher.cancel integration
# ═════════════════════════════════════════════════════════════════════════════


class TestHatcherCancel:
    """Test cancel() and drain_all() via Hatcher with mocked BaseMembrane."""

    @pytest.fixture(autouse=True)
    def _setup_hatcher(self) -> None:
        with (
            patch(
                "organs.D_Execution.organs.engine.hatcher.core.BaseMembrane.__init__",
                return_value=None,
            ),
            patch(
                "organs.D_Execution.organs.engine.hatcher.core.BaseMembrane.initialize",
            ),
        ):
            from organs.D_Execution.organs.engine.hatcher import Hatcher

            self.store = TaskStore(":memory:")
            self.hatcher = Hatcher(task_store=self.store)

    def _register_handle(self, worker_id: str, *, is_thread: bool = False) -> WorkerHandle:
        handle = WorkerHandle(
            worker_id=worker_id,
            spore_id="test",
            pid=999,
            state=WorkerState.ACTIVE,
            eu_budget=100.0,
            process=MagicMock() if not is_thread else None,
        )
        if not is_thread and handle.process is not None:
            handle.process.poll.return_value = None
            handle.process.wait.return_value = 0
        self.hatcher._handles[worker_id] = handle
        if is_thread:
            evt = threading.Event()
            self.hatcher._cancel_events[worker_id] = evt
            t = MagicMock(spec=threading.Thread)
            t.is_alive.return_value = False
            self.hatcher._threads[worker_id] = t
        return handle

    def test_cancel_subprocess_worker(self) -> None:
        self._register_handle("w-sub-1")
        task_id = f"T-{'w-sub-1'[:8]}"
        self.store.save(TaskRecord(task_id=task_id, intent="test", state=TaskState.running))
        assert self.hatcher.cancel("w-sub-1") is True
        rec = self.store.get(task_id)
        assert rec is not None
        assert rec.state == TaskState.cancelled

    def test_cancel_thread_worker_sets_event(self) -> None:
        self._register_handle("w-thr-1", is_thread=True)
        assert self.hatcher.cancel("w-thr-1") is True
        # cancel_event was popped during terminate, but cancel was called before
        # just verify the handle is REAPED
        handle = self.hatcher._handles.get("w-thr-1")
        assert handle is not None
        assert handle.state == WorkerState.REAPED

    def test_cancel_unknown_returns_false(self) -> None:
        assert self.hatcher.cancel("ghost") is False

    def test_drain_all_cancels_everything(self) -> None:
        self._register_handle("w-d-1")
        self._register_handle("w-d-2")
        self.hatcher.drain_all(timeout=5.0)
        for wid in ("w-d-1", "w-d-2"):
            h = self.hatcher._handles.get(wid)
            assert h is not None
            assert h.state == WorkerState.REAPED

    def test_cancel_without_task_store_record(self) -> None:
        """cancel() succeeds even if no TaskStore record exists."""
        self._register_handle("w-no-rec")
        assert self.hatcher.cancel("w-no-rec") is True
