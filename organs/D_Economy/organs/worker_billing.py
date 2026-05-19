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
# Worker Billing ≡ Worker
# 内涵 ≝ {Worker, Billing}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, WorkerBilling)}
# 功能 ⊢ {Worker_Billing, Init_Worker, Validate_Billing}
# =============================================================================

# ---
# domain: D-Economy
# layer: organ
# status: active
# ---

import logging
import sqlite3
import threading
import time
from pathlib import Path

_log = logging.getLogger(__name__)

_SCHEMA = """\
CREATE TABLE IF NOT EXISTS worker_costs (
    worker_id TEXT PRIMARY KEY,
    base_cost_per_eu REAL DEFAULT 1.0,
    total_eu_consumed REAL DEFAULT 0.0,
    total_tasks INTEGER DEFAULT 0,
    successful_tasks INTEGER DEFAULT 0,
    registered_at REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS task_billing (
    task_id TEXT PRIMARY KEY,
    worker_id TEXT NOT NULL,
    estimated_eu REAL NOT NULL,
    actual_eu REAL,
    cost REAL,
    success INTEGER,
    duration_s REAL,
    started_at REAL NOT NULL,
    completed_at REAL,
    FOREIGN KEY (worker_id) REFERENCES worker_costs(worker_id)
);
"""


class WorkerBilling:
    """Per-worker EU cost tracking and billing.

    Tracks actual EU consumed per worker per task,
    reconciles with estimated EU, and provides
    cost analytics for the economy system.
    """

    def __init__(self, db_path: str | Path) -> None:
        self._db_path = str(db_path)
        self._lock = threading.Lock()
        self._conn = sqlite3.connect(self._db_path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA journal_mode=WAL")
        self._conn.executescript(_SCHEMA)
        self._conn.commit()
        _log.info("[WorkerBilling] Initialised db=%s", self._db_path)

    # ------------------------------------------------------------------
    # Worker registration
    # ------------------------------------------------------------------

    def register_worker(self, worker_id: str, base_cost_per_eu: float = 1.0) -> None:
        """Register a worker with its base cost rate."""
        with self._lock:
            self._conn.execute(
                "INSERT OR IGNORE INTO worker_costs "
                "(worker_id, base_cost_per_eu, registered_at) VALUES (?, ?, ?)",
                (worker_id, base_cost_per_eu, time.time()),
            )
            self._conn.commit()
        _log.debug("[WorkerBilling] Registered worker %s", worker_id)

    # ------------------------------------------------------------------
    # Task lifecycle
    # ------------------------------------------------------------------

    def start_task(self, task_id: str, worker_id: str, estimated_eu: float) -> None:
        """Record task start with estimated EU."""
        with self._lock:
            self._conn.execute(
                "INSERT INTO task_billing "
                "(task_id, worker_id, estimated_eu, started_at) VALUES (?, ?, ?, ?)",
                (task_id, worker_id, estimated_eu, time.time()),
            )
            self._conn.commit()
        _log.debug(
            "[WorkerBilling] Task %s started for worker %s (est=%.2f EU)",
            task_id,
            worker_id,
            estimated_eu,
        )

    def complete_task(
        self,
        task_id: str,
        worker_id: str,
        actual_eu: float,
        success: bool,
        duration_s: float = 0.0,
    ) -> dict:
        """Record task completion with actual EU consumed.

        Returns billing summary with estimated_eu, actual_eu, cost, and
        variance (ratio of actual to estimated).
        """
        with self._lock:
            row = self._conn.execute(
                "SELECT estimated_eu FROM task_billing WHERE task_id = ?",
                (task_id,),
            ).fetchone()
            estimated_eu = row["estimated_eu"] if row else 0.0

            # Fetch worker cost rate
            w_row = self._conn.execute(
                "SELECT base_cost_per_eu FROM worker_costs WHERE worker_id = ?",
                (worker_id,),
            ).fetchone()
            rate = w_row["base_cost_per_eu"] if w_row else 1.0
            cost = actual_eu * rate

            now = time.time()
            self._conn.execute(
                "UPDATE task_billing SET actual_eu=?, cost=?, success=?, "
                "duration_s=?, completed_at=? WHERE task_id=?",
                (actual_eu, cost, int(success), duration_s, now, task_id),
            )

            # Update worker aggregates
            self._conn.execute(
                "UPDATE worker_costs SET "
                "total_eu_consumed = total_eu_consumed + ?, "
                "total_tasks = total_tasks + 1, "
                "successful_tasks = successful_tasks + ? "
                "WHERE worker_id = ?",
                (actual_eu, int(success), worker_id),
            )
            self._conn.commit()

        variance = (actual_eu / estimated_eu) if estimated_eu else 0.0
        summary = {
            "estimated_eu": estimated_eu,
            "actual_eu": actual_eu,
            "cost": cost,
            "variance": variance,
        }
        _log.info(
            "[WorkerBilling] Task %s completed: actual=%.2f est=%.2f var=%.2f",
            task_id,
            actual_eu,
            estimated_eu,
            variance,
        )
        return summary

    # ------------------------------------------------------------------
    # Queries
    # ------------------------------------------------------------------

    def get_worker_balance(self, worker_id: str) -> dict:
        """Get worker's total EU consumed, task count, avg cost."""
        with self._lock:
            row = self._conn.execute(
                "SELECT total_eu_consumed, total_tasks, successful_tasks, "
                "base_cost_per_eu FROM worker_costs WHERE worker_id = ?",
                (worker_id,),
            ).fetchone()
        if not row:
            return {
                "worker_id": worker_id,
                "total_eu_consumed": 0.0,
                "total_tasks": 0,
                "successful_tasks": 0,
                "avg_cost_per_task": 0.0,
            }
        total_eu = row["total_eu_consumed"]
        total_tasks = row["total_tasks"]
        return {
            "worker_id": worker_id,
            "total_eu_consumed": total_eu,
            "total_tasks": total_tasks,
            "successful_tasks": row["successful_tasks"],
            "avg_cost_per_task": (
                (total_eu * row["base_cost_per_eu"]) / total_tasks if total_tasks else 0.0
            ),
        }

    def get_task_billing(self, task_id: str) -> dict | None:
        """Get billing record for a specific task."""
        with self._lock:
            row = self._conn.execute(
                "SELECT task_id, worker_id, estimated_eu, actual_eu, cost, "
                "success, duration_s, started_at, completed_at "
                "FROM task_billing WHERE task_id = ?",
                (task_id,),
            ).fetchone()
        if not row:
            return None
        return dict(row)

    def get_cost_report(self, since: float | None = None) -> dict:
        """Aggregate cost report across all workers.

        Returns total EU consumed, per-worker breakdown, and efficiency
        ratio (estimated / actual).
        """
        with self._lock:
            if since is not None:
                rows = self._conn.execute(
                    "SELECT worker_id, SUM(actual_eu) as eu, SUM(cost) as cost, "
                    "COUNT(*) as tasks, SUM(estimated_eu) as est "
                    "FROM task_billing WHERE completed_at IS NOT NULL "
                    "AND completed_at >= ? GROUP BY worker_id",
                    (since,),
                ).fetchall()
            else:
                rows = self._conn.execute(
                    "SELECT worker_id, SUM(actual_eu) as eu, SUM(cost) as cost, "
                    "COUNT(*) as tasks, SUM(estimated_eu) as est "
                    "FROM task_billing WHERE completed_at IS NOT NULL "
                    "GROUP BY worker_id",
                ).fetchall()

        total_eu = 0.0
        total_cost = 0.0
        total_est = 0.0
        per_worker: list[dict] = []
        for r in rows:
            eu = r["eu"] or 0.0
            cost = r["cost"] or 0.0
            est = r["est"] or 0.0
            total_eu += eu
            total_cost += cost
            total_est += est
            per_worker.append(
                {
                    "worker_id": r["worker_id"],
                    "total_eu": eu,
                    "total_cost": cost,
                    "tasks": r["tasks"],
                }
            )

        return {
            "total_eu_consumed": total_eu,
            "total_cost": total_cost,
            "efficiency_ratio": (total_est / total_eu) if total_eu else 1.0,
            "per_worker": per_worker,
        }

    def get_overbudget_tasks(self, threshold: float = 1.5) -> list[dict]:
        """Tasks where actual_eu > threshold * estimated_eu."""
        with self._lock:
            rows = self._conn.execute(
                "SELECT task_id, worker_id, estimated_eu, actual_eu, cost "
                "FROM task_billing "
                "WHERE actual_eu IS NOT NULL AND estimated_eu > 0 "
                "AND actual_eu > ? * estimated_eu",
                (threshold,),
            ).fetchall()
        return [dict(r) for r in rows]

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------

    def close(self) -> None:
        """Close the database connection."""
        with self._lock:
            self._conn.close()
        _log.info("[WorkerBilling] Closed db=%s", self._db_path)
