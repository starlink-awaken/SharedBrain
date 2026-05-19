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
# Audit Trail Policy ≡ Module
# 内涵 ≝ {Audit, Trail, Policy}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, AuditTrailPolicy)}
# 功能 ⊢ {Audit_Trail, Trail_Policy, Policy_Init}
# =============================================================================

# ---
# domain: D-Immunity
# layer: organ
# status: active
# ---

# Append-only SQLite audit trail policy.
import json
import sqlite3
import threading
import time
import uuid

from organs.D_Immunity.organs.policies import PolicyResult, PolicyVerdict

_SCHEMA = """\
CREATE TABLE IF NOT EXISTS audit_trail (
    id          TEXT PRIMARY KEY,
    timestamp   REAL NOT NULL,
    actor       TEXT NOT NULL,
    action      TEXT NOT NULL,
    resource    TEXT NOT NULL DEFAULT '',
    verdict     TEXT NOT NULL,
    detail      TEXT NOT NULL DEFAULT '',
    context_json TEXT NOT NULL DEFAULT '{}'
);
CREATE INDEX IF NOT EXISTS idx_audit_ts ON audit_trail(timestamp);
CREATE INDEX IF NOT EXISTS idx_audit_actor ON audit_trail(actor);
"""


class AuditTrailPolicy:
    """Append-only audit trail backed by SQLite.

    Every call to ``evaluate`` logs the action and always returns ALLOW.
    The audit record itself is the enforcement mechanism — external
    reviewers / anomaly detectors consume it.

    Parameters
    ----------
    db_path : str
        Path to the SQLite database (created if absent).
    """

    def __init__(self, db_path: str = ":memory:") -> None:
        self._db_path = db_path
        self._lock = threading.Lock()
        self._conn = sqlite3.connect(db_path, check_same_thread=False)
        self._conn.execute("PRAGMA journal_mode=WAL")
        self._conn.executescript(_SCHEMA)
        self._conn.commit()

    def evaluate(self, context: dict) -> PolicyResult:
        """Log an audit record and return ALLOW.

        context keys:
            actor : str — who performed the action
            action : str — what was done
            resource : str — target resource
            verdict : str — upstream verdict (for recording)
            detail : str — human-readable detail
        """
        actor: str = context.get("actor", "unknown")
        action: str = context.get("action", "unknown")
        res: str = context.get("resource", "")
        verdict_str: str = context.get("verdict", "allow")
        detail: str = context.get("detail", "")
        record_id = uuid.uuid4().hex
        ts = time.time()

        with self._lock:
            self._conn.execute(
                "INSERT INTO audit_trail (id, timestamp, actor, action, resource, verdict, detail, context_json) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (record_id, ts, actor, action, res, verdict_str, detail, json.dumps(context)),
            )
            self._conn.commit()

        return PolicyResult(
            verdict=PolicyVerdict.ALLOW,
            policy_name="AuditTrailPolicy",
            reason=f"Audit recorded: {record_id}",
            metadata={"audit_id": record_id, "timestamp": ts},
        )

    def query_trail(
        self,
        actor: str | None = None,
        since: float | None = None,
        limit: int = 100,
    ) -> list[dict]:
        """Read audit records (for review / compliance)."""
        clauses: list[str] = []
        params: list = []
        if actor:
            clauses.append("actor = ?")
            params.append(actor)
        if since is not None:
            clauses.append("timestamp >= ?")
            params.append(since)
        where = " AND ".join(clauses) if clauses else "1=1"
        with self._lock:
            rows = self._conn.execute(
                f"SELECT id, timestamp, actor, action, resource, verdict, detail "  # noqa: S608 — where clauses built from parameterized internal filters, not user input
                f"FROM audit_trail WHERE {where} ORDER BY timestamp DESC LIMIT ?",
                [*params, limit],
            ).fetchall()
        return [
            {
                "id": r[0],
                "timestamp": r[1],
                "actor": r[2],
                "action": r[3],
                "resource": r[4],
                "verdict": r[5],
                "detail": r[6],
            }
            for r in rows
        ]

    def record_count(self) -> int:
        """Total number of audit records."""
        with self._lock:
            (count,) = self._conn.execute("SELECT COUNT(*) FROM audit_trail").fetchone()
        return count

    def close(self) -> None:
        """Close the database connection."""
        self._conn.close()
