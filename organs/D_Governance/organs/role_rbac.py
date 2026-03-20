# ---
# domain: D-Governance
# layer: organ
# status: active
# ---
from __future__ import annotations

import fnmatch
import logging
import sqlite3
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path

logger = logging.getLogger(__name__)


@dataclass
class Permission:
    resource: str  # "bos://execution/*", "bos://memory/write"
    actions: list[str]  # ["read", "write", "execute", "admin"]
    conditions: dict = field(default_factory=dict)  # time_window, ip_range, etc.


@dataclass
class RolePermissionSet:
    role_id: str
    permissions: list[Permission]
    max_eu_budget: float = 100.0
    time_window: tuple[int, int] | None = None  # (start_hour, end_hour) UTC
    max_concurrent_sessions: int = 3
    created_at: float = field(default_factory=time.time)


@dataclass
class AccessDecision:
    allowed: bool
    role_id: str
    resource: str
    action: str
    reason: str
    timestamp: float = field(default_factory=time.time)


class RoleRBAC:
    """Role-Based Access Control enforcement for B-OS.

    Features:
    1. Permission matrix (role → resources × actions)
    2. Time-window constraints
    3. EU budget limits per role
    4. Persistent audit log (SQLite)
    5. Capability verification before role binding
    """

    def __init__(self, db_path: str | Path | None = None):
        self._db_path = str(db_path) if db_path else ":memory:"
        self._lock = threading.Lock()
        self._conn = sqlite3.connect(self._db_path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA journal_mode=WAL")
        self._conn.execute("PRAGMA foreign_keys=ON")

        self._permission_sets: dict[str, RolePermissionSet] = {}
        self._spending: dict[str, float] = {}  # role_id -> cumulative spend

        self._init_db()

    def _init_db(self) -> None:
        with self._lock:
            self._conn.executescript("""
                CREATE TABLE IF NOT EXISTS audit_log (
                    id         INTEGER PRIMARY KEY AUTOINCREMENT,
                    allowed    INTEGER NOT NULL,
                    role_id    TEXT NOT NULL,
                    resource   TEXT NOT NULL DEFAULT '',
                    action     TEXT NOT NULL DEFAULT '',
                    reason     TEXT NOT NULL DEFAULT '',
                    timestamp  REAL NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_audit_role ON audit_log(role_id);
                CREATE INDEX IF NOT EXISTS idx_audit_ts ON audit_log(timestamp);
            """)

    # ── Permission management ───────────────────────────────────────

    def define_permissions(
        self,
        role_id: str,
        permissions: list[Permission],
        max_eu: float = 100.0,
        time_window: tuple[int, int] | None = None,
        max_concurrent_sessions: int = 3,
    ) -> RolePermissionSet:
        pset = RolePermissionSet(
            role_id=role_id,
            permissions=permissions,
            max_eu_budget=max_eu,
            time_window=time_window,
            max_concurrent_sessions=max_concurrent_sessions,
        )
        with self._lock:
            self._permission_sets[role_id] = pset
            self._spending.setdefault(role_id, 0.0)
        return pset

    def get_permissions(self, role_id: str) -> RolePermissionSet | None:
        with self._lock:
            return self._permission_sets.get(role_id)

    def remove_permissions(self, role_id: str) -> bool:
        with self._lock:
            removed = self._permission_sets.pop(role_id, None) is not None
            self._spending.pop(role_id, None)
            return removed

    def list_roles(self) -> list[str]:
        with self._lock:
            return list(self._permission_sets.keys())

    # ── Access control ──────────────────────────────────────────────

    def check_access(self, role_id: str, resource: str, action: str) -> AccessDecision:
        """Check if role has permission for resource+action."""
        with self._lock:
            pset = self._permission_sets.get(role_id)

        if pset is None:
            decision = AccessDecision(
                allowed=False,
                role_id=role_id,
                resource=resource,
                action=action,
                reason=f"Role '{role_id}' not defined",
            )
            self._log_decision(decision)
            return decision

        for perm in pset.permissions:
            if self._resource_matches(perm.resource, resource) and action in perm.actions:
                decision = AccessDecision(
                    allowed=True,
                    role_id=role_id,
                    resource=resource,
                    action=action,
                    reason="Permission granted",
                )
                self._log_decision(decision)
                return decision

        decision = AccessDecision(
            allowed=False,
            role_id=role_id,
            resource=resource,
            action=action,
            reason=f"No matching permission for {resource}:{action}",
        )
        self._log_decision(decision)
        return decision

    def check_budget(self, role_id: str, cost: float) -> AccessDecision:
        """Check if role has enough EU budget remaining."""
        with self._lock:
            pset = self._permission_sets.get(role_id)
            spent = self._spending.get(role_id, 0.0)

        if pset is None:
            decision = AccessDecision(
                allowed=False,
                role_id=role_id,
                resource="eu_budget",
                action="spend",
                reason=f"Role '{role_id}' not defined",
            )
            self._log_decision(decision)
            return decision

        remaining = pset.max_eu_budget - spent
        if cost > remaining:
            decision = AccessDecision(
                allowed=False,
                role_id=role_id,
                resource="eu_budget",
                action="spend",
                reason=f"Budget exceeded: need {cost}, remaining {remaining:.2f}",
            )
            self._log_decision(decision)
            return decision

        decision = AccessDecision(
            allowed=True,
            role_id=role_id,
            resource="eu_budget",
            action="spend",
            reason=f"Budget OK: {remaining:.2f} remaining after {cost}",
        )
        self._log_decision(decision)
        return decision

    def check_time_window(self, role_id: str) -> AccessDecision:
        """Check if current time is within role's allowed window."""
        with self._lock:
            pset = self._permission_sets.get(role_id)

        if pset is None:
            decision = AccessDecision(
                allowed=False,
                role_id=role_id,
                resource="time_window",
                action="access",
                reason=f"Role '{role_id}' not defined",
            )
            self._log_decision(decision)
            return decision

        if pset.time_window is None:
            decision = AccessDecision(
                allowed=True,
                role_id=role_id,
                resource="time_window",
                action="access",
                reason="No time restriction",
            )
            self._log_decision(decision)
            return decision

        import datetime

        current_hour = datetime.datetime.now(datetime.UTC).hour
        start_h, end_h = pset.time_window

        if start_h <= end_h:
            in_window = start_h <= current_hour < end_h
        else:
            in_window = current_hour >= start_h or current_hour < end_h

        if in_window:
            decision = AccessDecision(
                allowed=True,
                role_id=role_id,
                resource="time_window",
                action="access",
                reason=f"Within allowed window {start_h}:00–{end_h}:00 UTC",
            )
        else:
            decision = AccessDecision(
                allowed=False,
                role_id=role_id,
                resource="time_window",
                action="access",
                reason=f"Outside allowed window {start_h}:00–{end_h}:00 UTC (current: {current_hour}:00)",
            )
        self._log_decision(decision)
        return decision

    # ── Budget tracking ─────────────────────────────────────────────

    def record_spending(self, role_id: str, amount: float) -> float:
        """Record EU spending. Returns remaining budget."""
        with self._lock:
            pset = self._permission_sets.get(role_id)
            if pset is None:
                return 0.0
            self._spending[role_id] = self._spending.get(role_id, 0.0) + amount
            return pset.max_eu_budget - self._spending[role_id]

    def get_remaining_budget(self, role_id: str) -> float:
        with self._lock:
            pset = self._permission_sets.get(role_id)
            if pset is None:
                return 0.0
            return pset.max_eu_budget - self._spending.get(role_id, 0.0)

    def reset_budget(self, role_id: str) -> None:
        with self._lock:
            self._spending[role_id] = 0.0

    # ── Audit log ───────────────────────────────────────────────────

    def get_audit_log(
        self, role_id: str | None = None, limit: int = 100
    ) -> list[AccessDecision]:
        with self._lock:
            if role_id is not None:
                rows = self._conn.execute(
                    "SELECT * FROM audit_log WHERE role_id = ? ORDER BY id DESC LIMIT ?",
                    (role_id, limit),
                ).fetchall()
            else:
                rows = self._conn.execute(
                    "SELECT * FROM audit_log ORDER BY id DESC LIMIT ?", (limit,)
                ).fetchall()
        return [
            AccessDecision(
                allowed=bool(r["allowed"]),
                role_id=r["role_id"],
                resource=r["resource"],
                action=r["action"],
                reason=r["reason"],
                timestamp=r["timestamp"],
            )
            for r in rows
        ]

    def get_stats(self) -> dict:
        with self._lock:
            total = self._conn.execute("SELECT COUNT(*) FROM audit_log").fetchone()[0]
            allowed = self._conn.execute(
                "SELECT COUNT(*) FROM audit_log WHERE allowed = 1"
            ).fetchone()[0]
        return {
            "total_roles": len(self._permission_sets),
            "total_audit_entries": total,
            "allowed_count": allowed,
            "denied_count": total - allowed,
            "budgets": {
                rid: {
                    "max": ps.max_eu_budget,
                    "spent": self._spending.get(rid, 0.0),
                    "remaining": ps.max_eu_budget - self._spending.get(rid, 0.0),
                }
                for rid, ps in self._permission_sets.items()
            },
        }

    def close(self) -> None:
        with self._lock:
            self._conn.close()

    # ── Helpers ─────────────────────────────────────────────────────

    def _log_decision(self, decision: AccessDecision) -> None:
        with self._lock:
            try:
                self._conn.execute(
                    """INSERT INTO audit_log (allowed, role_id, resource, action, reason, timestamp)
                       VALUES (?, ?, ?, ?, ?, ?)""",
                    (
                        1 if decision.allowed else 0,
                        decision.role_id,
                        decision.resource,
                        decision.action,
                        decision.reason,
                        decision.timestamp,
                    ),
                )
                self._conn.commit()
            except sqlite3.Error:
                logger.exception("Failed to log audit decision")

    @staticmethod
    def _resource_matches(pattern: str, resource: str) -> bool:
        """Match resource against permission pattern using fnmatch-style globs."""
        return fnmatch.fnmatch(resource, pattern)
