from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 2.0.0
Owner: '@Engineer'
Authority: organs/D-Economy/AGENTS.md
Layer: L3
Summary: 'EconomyController — top-level orchestrator for the D-Economy domain.'
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Economy Controller ≡ Module
# 内涵 ≝ {Economy, Controller}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, EconomyController)}
# 功能 ⊢ {Economy_Controller, Init_Economy, Validate_Controller}
# =============================================================================



import logging
import sqlite3
import time

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError as exc:
    raise RuntimeError(
        "EconomyController requires BaseMembrane; refusing to degrade silently to a plain object."
    ) from exc

_log = logging.getLogger(__name__)


def _lazy_energy_ledger(db_path: str):  # noqa: ANN202
    """Lazy-import EnergyLedger to avoid circular dependencies."""
    from organs.D_Economy.organs.energy_ledger import EnergyLedger

    return EnergyLedger(db_path)


def _lazy_reputation_ledger(db_path: str):  # noqa: ANN202
    """Lazy-import ReputationLedger to avoid circular dependencies."""
    from organs.D_Economy.organs.reputation_ledger import ReputationLedger

    return ReputationLedger(db_path)


def _lazy_utility_scorer():  # noqa: ANN202
    """Lazy-import UtilityScorer to avoid circular dependencies."""
    from organs.D_Economy.organs.utility_scorer import UtilityScorer

    return UtilityScorer()


class EconomyController(BaseMembrane):
    """Top-level controller for the D-Economy domain.

    Coordinates EnergyLedger, ReputationLedger, and UtilityScorer
    into a unified economic governance layer with per-role budget management.
    """

    def __init__(self, db_path: str | None = None) -> None:
        super().__init__(metadata_path="organs/D-Economy/organs/economy_controller.py")
        self.db_path = db_path or ":memory:"

        self._energy = _lazy_energy_ledger(self.db_path)
        self._reputation = _lazy_reputation_ledger(self.db_path)
        self._utility = _lazy_utility_scorer()

        # Per-role budget tracking (separate from the global EU ledger)
        self._budget_conn = sqlite3.connect(":memory:")
        self._budget_conn.row_factory = sqlite3.Row
        self._budget_conn.executescript("""
            CREATE TABLE IF NOT EXISTS role_budgets (
                role_id     TEXT PRIMARY KEY,
                allocated   REAL NOT NULL DEFAULT 0.0,
                spent       REAL NOT NULL DEFAULT 0.0
            );
            CREATE TABLE IF NOT EXISTS worker_costs (
                worker_id   TEXT PRIMARY KEY,
                eu_per_task REAL NOT NULL DEFAULT 1.0
            );
        """)
        _log.debug("[EconomyController] Initialised (db=%s).", self.db_path)

    # ------------------------------------------------------------------
    # Budget management
    # ------------------------------------------------------------------

    def allocate_budget(self, role_id: str, eu_amount: float) -> bool:
        """Allocate EU budget to a role. Returns True if sufficient global funds."""
        if eu_amount <= 0:
            return False
        global_balance = self._energy.get_balance()
        if global_balance < eu_amount:
            return False
        cur = self._budget_conn.execute(
            "SELECT allocated, spent FROM role_budgets WHERE role_id = ?",
            (role_id,),
        )
        row = cur.fetchone()
        if row:
            new_allocated = row["allocated"] + eu_amount
            self._budget_conn.execute(
                "UPDATE role_budgets SET allocated = ? WHERE role_id = ?",
                (new_allocated, role_id),
            )
        else:
            self._budget_conn.execute(
                "INSERT INTO role_budgets (role_id, allocated, spent) VALUES (?, ?, 0.0)",
                (role_id, eu_amount),
            )
        self._budget_conn.commit()
        return True

    def charge_task(self, role_id: str, task_id: str, eu_cost: float) -> bool:
        """Deduct EU for task execution. Returns False if budget exceeded."""
        if eu_cost <= 0:
            return False
        cur = self._budget_conn.execute(
            "SELECT allocated, spent FROM role_budgets WHERE role_id = ?",
            (role_id,),
        )
        row = cur.fetchone()
        if not row:
            return False
        remaining = row["allocated"] - row["spent"]
        if eu_cost > remaining:
            return False
        new_spent = row["spent"] + eu_cost
        self._budget_conn.execute(
            "UPDATE role_budgets SET spent = ? WHERE role_id = ?",
            (new_spent, role_id),
        )
        self._budget_conn.commit()
        # Record in global energy ledger
        self._energy.deduct_eu(
            agent_id=role_id,
            operation="TASK_CHARGE",
            ref_id=task_id,
            amount=eu_cost,
        )
        return True

    # ------------------------------------------------------------------
    # Worker selection
    # ------------------------------------------------------------------

    def set_worker_cost(self, worker_id: str, eu_per_task: float) -> None:
        """Register or update cost-per-task for a worker."""
        self._budget_conn.execute(
            "INSERT INTO worker_costs (worker_id, eu_per_task) VALUES (?, ?) "
            "ON CONFLICT(worker_id) DO UPDATE SET eu_per_task = ?",
            (worker_id, eu_per_task, eu_per_task),
        )
        self._budget_conn.commit()

    def get_cheapest_worker(self, capability: str, candidates: list[str]) -> str | None:
        """Select cheapest capable worker based on EU cost estimates.

        Workers whose reputation circuit-breaker is open are excluded.
        Among remaining candidates, the one with the lowest registered
        ``eu_per_task`` is returned.  Unknown workers default to cost 1.0.
        """
        if not candidates:
            return None
        eligible: list[tuple[str, float]] = []
        for wid in candidates:
            if self._reputation.is_node_circuit_open(wid):
                continue
            cur = self._budget_conn.execute(
                "SELECT eu_per_task FROM worker_costs WHERE worker_id = ?",
                (wid,),
            )
            row = cur.fetchone()
            cost = row["eu_per_task"] if row else 1.0
            eligible.append((wid, cost))
        if not eligible:
            return None
        eligible.sort(key=lambda x: x[1])
        return eligible[0][0]

    # ------------------------------------------------------------------
    # Status & reporting
    # ------------------------------------------------------------------

    def get_budget_status(self, role_id: str) -> dict:
        """Return {allocated, spent, remaining, reputation_score}."""
        cur = self._budget_conn.execute(
            "SELECT allocated, spent FROM role_budgets WHERE role_id = ?",
            (role_id,),
        )
        row = cur.fetchone()
        allocated = row["allocated"] if row else 0.0
        spent = row["spent"] if row else 0.0
        remaining = allocated - spent
        reputation_score = self._reputation.get_reputation(role_id)
        return {
            "allocated": allocated,
            "spent": spent,
            "remaining": remaining,
            "reputation_score": reputation_score,
        }

    def get_worker_balance(self, worker_id: str) -> float:
        """Return current EU balance for a specific physical worker."""
        return self._energy.get_agent_balance(worker_id)

    def record_task_outcome(self, worker_id: str, success: bool, eu_spent: float) -> None:
        """Update reputation based on task outcome."""
        quality = 0.8 if success else 0.2
        self._reputation.report_outcome(worker_id, success, quality=quality)
        _log.info(
            "[EconomyController] Recorded outcome for %s: success=%s eu=%.2f",
            worker_id,
            success,
            eu_spent,
        )

    def health_check(self) -> dict:
        """Return economy subsystem health status."""
        try:
            global_balance = self._energy.get_balance()
            energy_ok = True
        except (OSError, RuntimeError, ValueError):
            global_balance = 0.0
            energy_ok = False

        try:
            _ = self._reputation.get_reputation("__health_probe__")
            reputation_ok = True
        except (OSError, RuntimeError, ValueError):
            reputation_ok = False

        return {
            "status": "healthy" if (energy_ok and reputation_ok) else "degraded",
            "energy_ledger": energy_ok,
            "reputation_ledger": reputation_ok,
            "global_balance": global_balance,
            "timestamp": time.time(),
        }

    def validate_internal_state(self) -> bool:
        """Return True when subsystems are reachable."""
        h = self.health_check()
        return h["status"] == "healthy"

    def close(self) -> None:
        """Release internal resources."""
        if self._budget_conn:
            self._budget_conn.close()
            self._budget_conn = None  # type: ignore[assignment]
        if hasattr(self._energy, "close"):
            self._energy.close()
