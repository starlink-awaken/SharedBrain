from __future__ import annotations

"""
---
Type: test
Status: active
Layer: D-Execution
Summary: Unit tests for SwarmStateStore SQLite persistence and integration
  with SwarmLifecycleManager.
Owner: SharedBrain
Version: 1.0.0
Authority: tests/unit/organs/D-Execution
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Swarm State Store ≡ Test
# 内涵 ≝ {Test, Swarm, State, Store}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestSwarmStateStore)}
# 功能 ⊢ {Test_Swarm, Swarm_State, State_Init}
# =============================================================================


import sqlite3
import threading
from pathlib import Path
from unittest.mock import MagicMock

import pytest

from nucleus.Z_Spore.interfaces.swarm import (
    TaskResult,
    WorkerHandle,
    WorkerState,
)
from organs.D_Execution.organs.engine.swarm_state_store import SwarmStateStore

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_handle(
    worker_id: str = "w-001",
    spore_id: str = "test-spore",
    pid: int = 1234,
    state: WorkerState = WorkerState.ACTIVE,
    eu_budget: float = 500.0,
    eu_consumed: float = 10.0,
    capabilities: list[str] | None = None,
) -> WorkerHandle:
    return WorkerHandle(
        worker_id=worker_id,
        spore_id=spore_id,
        pid=pid,
        state=state,
        eu_budget=eu_budget,
        eu_consumed=eu_consumed,
        capabilities=capabilities or ["code.gen"],
    )


# ===========================================================================
# Tests — SwarmStateStore standalone
# ===========================================================================


class TestStoreCreation:
    """Test store creation and schema."""

    def test_tables_created(self, tmp_path: Path) -> None:
        db = tmp_path / "swarm.db"
        store = SwarmStateStore(db)
        conn = sqlite3.connect(str(db))
        cur = conn.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
        tables = {row[0] for row in cur.fetchall()}
        conn.close()
        store.close()
        assert "workers" in tables
        assert "task_results" in tables
        assert "state_transitions" in tables

    def test_wal_mode_enabled(self, tmp_path: Path) -> None:
        db = tmp_path / "swarm.db"
        store = SwarmStateStore(db)
        conn = sqlite3.connect(str(db))
        mode = conn.execute("PRAGMA journal_mode").fetchone()[0]
        conn.close()
        store.close()
        assert mode == "wal"


class TestSaveAndLoadWorkers:
    """Test save_worker and load_workers round-trip."""

    def test_round_trip(self, tmp_path: Path) -> None:
        store = SwarmStateStore(tmp_path / "swarm.db")
        h = _make_handle()
        store.save_worker(h)
        rows = store.load_workers()
        store.close()
        assert len(rows) == 1
        row = rows[0]
        assert row["worker_id"] == "w-001"
        assert row["spore_id"] == "test-spore"
        assert row["state"] == "ACTIVE"
        assert row["eu_budget"] == 500.0
        assert row["capabilities"] == ["code.gen"]

    def test_upsert_updates_existing(self, tmp_path: Path) -> None:
        store = SwarmStateStore(tmp_path / "swarm.db")
        h = _make_handle(eu_consumed=10.0)
        store.save_worker(h)
        h.eu_consumed = 200.0
        store.save_worker(h)
        rows = store.load_workers()
        store.close()
        assert len(rows) == 1
        assert rows[0]["eu_consumed"] == 200.0


class TestSaveTaskResult:
    """Test save_task_result persistence."""

    def test_persist_and_query(self, tmp_path: Path) -> None:
        store = SwarmStateStore(tmp_path / "swarm.db")
        store.save_task_result(
            "w-001",
            {
                "task_id": "t-1",
                "success": True,
                "output": "hello",
                "eu_consumed": 5.0,
                "duration_s": 1.2,
                "quality_score": 0.95,
                "error": "",
            },
        )
        conn = sqlite3.connect(str(tmp_path / "swarm.db"))
        conn.row_factory = sqlite3.Row
        rows = conn.execute("SELECT * FROM task_results").fetchall()
        conn.close()
        store.close()
        assert len(rows) == 1
        assert rows[0]["worker_id"] == "w-001"
        assert rows[0]["task_id"] == "t-1"
        assert rows[0]["success"] == 1
        assert rows[0]["eu_consumed"] == 5.0


class TestRecordTransition:
    """Test record_transition audit trail."""

    def test_audit_trail(self, tmp_path: Path) -> None:
        store = SwarmStateStore(tmp_path / "swarm.db")
        store.record_transition("w-001", "HATCHING", "ACTIVE", reason="booted")
        store.record_transition("w-001", "ACTIVE", "REAPED", reason="done")
        conn = sqlite3.connect(str(tmp_path / "swarm.db"))
        conn.row_factory = sqlite3.Row
        rows = conn.execute("SELECT * FROM state_transitions ORDER BY id").fetchall()
        conn.close()
        store.close()
        assert len(rows) == 2
        assert rows[0]["from_state"] == "HATCHING"
        assert rows[0]["to_state"] == "ACTIVE"
        assert rows[1]["to_state"] == "REAPED"
        assert rows[0]["reason"] == "booted"


class TestMarkReaped:
    """Test mark_reaped filters from load_workers."""

    def test_reaped_excluded_from_load(self, tmp_path: Path) -> None:
        store = SwarmStateStore(tmp_path / "swarm.db")
        store.save_worker(_make_handle("w-001"))
        store.save_worker(_make_handle("w-002", state=WorkerState.HATCHING))
        store.mark_reaped("w-001")
        rows = store.load_workers()
        store.close()
        assert len(rows) == 1
        assert rows[0]["worker_id"] == "w-002"


class TestRecoveryCandidates:
    """Test get_recovery_candidates returns only ACTIVE/HATCHING."""

    def test_only_active_and_hatching(self, tmp_path: Path) -> None:
        store = SwarmStateStore(tmp_path / "swarm.db")
        store.save_worker(_make_handle("w-active", state=WorkerState.ACTIVE))
        store.save_worker(_make_handle("w-hatch", state=WorkerState.HATCHING))
        store.save_worker(_make_handle("w-starving", state=WorkerState.STARVING))
        store.save_worker(_make_handle("w-reaped", state=WorkerState.REAPED))
        candidates = store.get_recovery_candidates()
        store.close()
        ids = {c["worker_id"] for c in candidates}
        assert ids == {"w-active", "w-hatch"}


class TestConcurrentWrites:
    """Test concurrent writes (thread safety)."""

    def test_parallel_inserts(self, tmp_path: Path) -> None:
        store = SwarmStateStore(tmp_path / "swarm.db")
        errors: list[Exception] = []

        def writer(idx: int) -> None:
            try:
                store.save_worker(_make_handle(f"w-{idx}"))
            except Exception as exc:  # noqa: BLE001
                errors.append(exc)

        threads = [threading.Thread(target=writer, args=(i,)) for i in range(20)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        rows = store.load_workers()
        store.close()
        assert not errors, f"Concurrent write errors: {errors}"
        assert len(rows) == 20


# ===========================================================================
# Tests — SwarmLifecycleManager integration with db_path
# ===========================================================================


def _make_spore_config(spore_id: str = "test-spore") -> dict:
    return {
        "id": spore_id,
        "handler_type": "cli_subprocess",
        "cli_command_template": "echo '{TASK_PROMPT}'",
        "capabilities": ["test.capability.*"],
        "cost_class": "low",
        "eu_budget": 500.0,
    }


class TestLifecycleManagerWithDb:
    """Test SwarmLifecycleManager with db_path saves state."""

    @pytest.fixture()
    def manager(self, tmp_path: Path):
        mock_hatcher = MagicMock()
        mock_hatcher.hatch.return_value = _make_handle(state=WorkerState.HATCHING)
        mock_registry = MagicMock()
        mock_registry.resolve.return_value = _make_spore_config()
        mock_registry.get.return_value = _make_spore_config()

        from organs.D_Execution.organs.swarm_lifecycle_manager import SwarmLifecycleManager

        mgr = SwarmLifecycleManager(
            spore_registry=mock_registry,
            hatcher=mock_hatcher,
            db_path=tmp_path / "swarm.db",
        )
        yield mgr
        mgr.shutdown()

    def test_hatch_persists_worker(self, manager, tmp_path: Path) -> None:
        assert manager._state_store is not None
        handle = manager._do_hatch(_make_spore_config(), "do stuff", eu_budget=100.0)
        rows = manager._state_store.load_workers()
        assert any(r["worker_id"] == handle.worker_id for r in rows)

    def test_record_task_result_persists(self, manager, tmp_path: Path) -> None:
        handle = manager._do_hatch(_make_spore_config(), "task", eu_budget=100.0)
        manager._transition_state(handle.worker_id, WorkerState.ACTIVE, _from=None)
        result = TaskResult(
            task_id="t-1",
            worker_id=handle.worker_id,
            success=True,
            eu_consumed=5.0,
        )
        manager.record_task_result(result)
        conn = sqlite3.connect(str(tmp_path / "swarm.db"))
        conn.row_factory = sqlite3.Row
        rows = conn.execute("SELECT * FROM task_results").fetchall()
        conn.close()
        assert len(rows) >= 1
        assert rows[0]["task_id"] == "t-1"


class TestRecoverFromCrash:
    """Test recover_from_crash marks crashed workers as REAPED."""

    def test_crash_recovery(self, tmp_path: Path) -> None:
        db = tmp_path / "swarm.db"
        store = SwarmStateStore(db)
        store.save_worker(_make_handle("w-crash-1", state=WorkerState.ACTIVE))
        store.save_worker(_make_handle("w-crash-2", state=WorkerState.HATCHING))
        store.save_worker(_make_handle("w-safe", state=WorkerState.REAPED))
        store.close()

        mock_hatcher = MagicMock()
        mock_registry = MagicMock()
        from organs.D_Execution.organs.swarm_lifecycle_manager import SwarmLifecycleManager

        mgr = SwarmLifecycleManager(
            spore_registry=mock_registry,
            hatcher=mock_hatcher,
            db_path=db,
        )
        recovered = mgr.recover_from_crash()
        assert set(recovered) == {"w-crash-1", "w-crash-2"}

        candidates = mgr._state_store.get_recovery_candidates()
        assert len(candidates) == 0
        mgr.shutdown()
