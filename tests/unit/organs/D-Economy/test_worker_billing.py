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
# Test Worker Billing ≡ Test
# 内涵 ≝ {Test, Worker, Billing}
# 外延 ≝ {e | e ∈ D-Economy ∧ implements(e, TestWorkerBilling)}
# 功能 ⊢ {Test_Worker, Worker_Billing, Billing_Init}
# =============================================================================

# ---
# domain: D-Economy
# layer: test
# status: active
# ---

import sqlite3
import threading
from pathlib import Path

import pytest

from organs.D_Economy.organs.worker_billing import WorkerBilling


@pytest.fixture()
def billing(tmp_path: Path) -> WorkerBilling:
    b = WorkerBilling(tmp_path / "billing.db")
    yield b
    b.close()


# ------------------------------------------------------------------
# 1. register_worker creates DB record
# ------------------------------------------------------------------


def test_register_worker_creates_record(billing: WorkerBilling) -> None:
    billing.register_worker("w1", base_cost_per_eu=2.0)
    bal = billing.get_worker_balance("w1")
    assert bal["worker_id"] == "w1"
    assert bal["total_eu_consumed"] == 0.0
    assert bal["total_tasks"] == 0


# ------------------------------------------------------------------
# 2. start_task records estimated_eu
# ------------------------------------------------------------------


def test_start_task_records_estimated_eu(billing: WorkerBilling) -> None:
    billing.register_worker("w1")
    billing.start_task("t1", "w1", estimated_eu=10.0)
    rec = billing.get_task_billing("t1")
    assert rec is not None
    assert rec["estimated_eu"] == 10.0
    assert rec["actual_eu"] is None


# ------------------------------------------------------------------
# 3. complete_task calculates cost correctly
# ------------------------------------------------------------------


def test_complete_task_calculates_cost(billing: WorkerBilling) -> None:
    billing.register_worker("w1", base_cost_per_eu=2.5)
    billing.start_task("t1", "w1", estimated_eu=10.0)
    result = billing.complete_task("t1", "w1", actual_eu=8.0, success=True, duration_s=1.0)
    assert result["cost"] == pytest.approx(20.0)  # 8.0 * 2.5
    assert result["actual_eu"] == 8.0


# ------------------------------------------------------------------
# 4. complete_task returns variance
# ------------------------------------------------------------------


def test_complete_task_returns_variance(billing: WorkerBilling) -> None:
    billing.register_worker("w1")
    billing.start_task("t1", "w1", estimated_eu=10.0)
    result = billing.complete_task("t1", "w1", actual_eu=15.0, success=True)
    assert result["variance"] == pytest.approx(1.5)
    assert result["estimated_eu"] == 10.0
    assert result["actual_eu"] == 15.0


# ------------------------------------------------------------------
# 5. get_worker_balance aggregates correctly
# ------------------------------------------------------------------


def test_get_worker_balance_aggregates(billing: WorkerBilling) -> None:
    billing.register_worker("w1", base_cost_per_eu=1.0)
    billing.start_task("t1", "w1", estimated_eu=5.0)
    billing.complete_task("t1", "w1", actual_eu=4.0, success=True)
    billing.start_task("t2", "w1", estimated_eu=6.0)
    billing.complete_task("t2", "w1", actual_eu=7.0, success=True)

    bal = billing.get_worker_balance("w1")
    assert bal["total_eu_consumed"] == pytest.approx(11.0)
    assert bal["total_tasks"] == 2
    assert bal["successful_tasks"] == 2
    assert bal["avg_cost_per_task"] == pytest.approx(5.5)


# ------------------------------------------------------------------
# 6. get_task_billing returns correct record
# ------------------------------------------------------------------


def test_get_task_billing_returns_record(billing: WorkerBilling) -> None:
    billing.register_worker("w1")
    billing.start_task("t1", "w1", estimated_eu=10.0)
    billing.complete_task("t1", "w1", actual_eu=9.0, success=True, duration_s=2.5)

    rec = billing.get_task_billing("t1")
    assert rec is not None
    assert rec["worker_id"] == "w1"
    assert rec["actual_eu"] == 9.0
    assert rec["duration_s"] == 2.5
    assert rec["success"] == 1
    assert rec["completed_at"] is not None


def test_get_task_billing_missing(billing: WorkerBilling) -> None:
    assert billing.get_task_billing("nonexistent") is None


# ------------------------------------------------------------------
# 7. get_cost_report aggregates across workers
# ------------------------------------------------------------------


def test_get_cost_report_aggregates(billing: WorkerBilling) -> None:
    billing.register_worker("w1", base_cost_per_eu=1.0)
    billing.register_worker("w2", base_cost_per_eu=2.0)

    billing.start_task("t1", "w1", estimated_eu=10.0)
    billing.complete_task("t1", "w1", actual_eu=8.0, success=True)
    billing.start_task("t2", "w2", estimated_eu=5.0)
    billing.complete_task("t2", "w2", actual_eu=6.0, success=True)

    report = billing.get_cost_report()
    assert report["total_eu_consumed"] == pytest.approx(14.0)
    assert report["total_cost"] == pytest.approx(20.0)  # 8*1 + 6*2
    assert len(report["per_worker"]) == 2
    assert report["efficiency_ratio"] == pytest.approx(15.0 / 14.0)


# ------------------------------------------------------------------
# 8. get_overbudget_tasks with threshold filtering
# ------------------------------------------------------------------


def test_get_overbudget_tasks(billing: WorkerBilling) -> None:
    billing.register_worker("w1")
    # Under budget
    billing.start_task("t1", "w1", estimated_eu=10.0)
    billing.complete_task("t1", "w1", actual_eu=10.0, success=True)
    # Over budget (2x)
    billing.start_task("t2", "w1", estimated_eu=5.0)
    billing.complete_task("t2", "w1", actual_eu=10.0, success=True)
    # Slightly over (1.3x) — below default 1.5 threshold
    billing.start_task("t3", "w1", estimated_eu=10.0)
    billing.complete_task("t3", "w1", actual_eu=13.0, success=True)

    over = billing.get_overbudget_tasks(threshold=1.5)
    assert len(over) == 1
    assert over[0]["task_id"] == "t2"


# ------------------------------------------------------------------
# 9. Multiple tasks per worker accumulate
# ------------------------------------------------------------------


def test_multiple_tasks_accumulate(billing: WorkerBilling) -> None:
    billing.register_worker("w1", base_cost_per_eu=1.0)
    for i in range(5):
        tid = f"t{i}"
        billing.start_task(tid, "w1", estimated_eu=2.0)
        billing.complete_task(tid, "w1", actual_eu=3.0, success=True)

    bal = billing.get_worker_balance("w1")
    assert bal["total_tasks"] == 5
    assert bal["total_eu_consumed"] == pytest.approx(15.0)


# ------------------------------------------------------------------
# 10. Concurrent billing (thread safety)
# ------------------------------------------------------------------


def test_concurrent_billing(tmp_path: Path) -> None:
    billing = WorkerBilling(tmp_path / "concurrent.db")
    billing.register_worker("w1")
    errors: list[Exception] = []

    def run_task(idx: int) -> None:
        try:
            tid = f"t{idx}"
            billing.start_task(tid, "w1", estimated_eu=1.0)
            billing.complete_task(tid, "w1", actual_eu=1.0, success=True)
        except (sqlite3.Error, ValueError, KeyError) as exc:
            errors.append(exc)

    threads = [threading.Thread(target=run_task, args=(i,)) for i in range(20)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    billing_obj = billing
    assert not errors
    bal = billing_obj.get_worker_balance("w1")
    assert bal["total_tasks"] == 20
    assert bal["total_eu_consumed"] == pytest.approx(20.0)
    billing.close()


# ------------------------------------------------------------------
# 11. WAL mode enabled
# ------------------------------------------------------------------


def test_wal_mode_enabled(tmp_path: Path) -> None:
    billing = WorkerBilling(tmp_path / "wal.db")
    conn = sqlite3.connect(str(tmp_path / "wal.db"))
    mode = conn.execute("PRAGMA journal_mode").fetchone()[0]
    conn.close()
    billing.close()
    assert mode.lower() == "wal"


# ------------------------------------------------------------------
# 12. complete_task with failure updates stats
# ------------------------------------------------------------------


def test_complete_task_failure_updates_stats(billing: WorkerBilling) -> None:
    billing.register_worker("w1")
    billing.start_task("t1", "w1", estimated_eu=10.0)
    billing.complete_task("t1", "w1", actual_eu=7.0, success=False)

    bal = billing.get_worker_balance("w1")
    assert bal["total_tasks"] == 1
    assert bal["successful_tasks"] == 0
    assert bal["total_eu_consumed"] == pytest.approx(7.0)

    rec = billing.get_task_billing("t1")
    assert rec is not None
    assert rec["success"] == 0
