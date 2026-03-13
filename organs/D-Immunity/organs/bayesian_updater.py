from __future__ import annotations

import logging
import sqlite3
from datetime import UTC, datetime

from nucleus.Z_Microkernel.organs.paths import ProjectPaths

try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
except ImportError:
    try:
        from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
    except ImportError:
        BaseMembrane = object  # type: ignore[misc,assignment]

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L0-L2
Constraint: "[!!] AUTO_ADDED_METADATA"
Summary: 'Bayesian threat prediction model using Beta-Binomial conjugate updates.'
Tags:
- bayesian
- threat-prediction
- auto-metadata
Authority: organs/D-Immunity/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Bayesian Updater ≡ Module
# 内涵 ≝ {Bayesian, Updater}
# 外延 ≝ {e | e ∈ D-Immunity ∧ implements(e, BayesianUpdater)}
# 功能 ⊢ {Bayesian_Updater, Init_Bayesian, Validate_Updater}
# =============================================================================


_log = logging.getLogger(__name__)


class BayesianUpdater(BaseMembrane):
    """Bayesian threat prediction model using Beta-Binomial conjugate updates."""

    def __init__(self) -> None:
        super().__init__(metadata_path="organs/D-Immunity/organs/bayesian_updater.py")
        self.weights: dict[str, dict] = {}
        self.perf_db = str(ProjectPaths.get_core_db_path("performance.db"))
        self._init_db()
        _log.info("BayesianUpdater initialized")

    def _init_db(self) -> None:
        conn = sqlite3.connect(self.perf_db)
        conn.execute(
            "CREATE TABLE IF NOT EXISTS performance_log (id INTEGER, role_id TEXT, score REAL)"
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS threat_weights (
                threat_type TEXT PRIMARY KEY,
                alpha REAL DEFAULT 1.0,
                beta REAL DEFAULT 1.0,
                total_observations INTEGER DEFAULT 0,
                last_updated TEXT
            )
            """
        )
        conn.commit()
        conn.close()

    def record_performance(self, role_id: str, mat_ids: list, score: float) -> None:
        _log.info("Recording perf: %s -> %s", role_id, score)
        conn = sqlite3.connect(self.perf_db)
        conn.execute("INSERT INTO performance_log (role_id, score) VALUES (?, ?)", (role_id, score))
        conn.commit()
        conn.close()

    def update_threat_weights(self, threat_type: str, occurred: bool) -> None:
        """Update Bayesian posterior for a threat type.

        Uses Beta-Binomial conjugate: alpha += 1 if threat occurred, beta += 1 otherwise.

        Args:
            threat_type: category string (e.g. "WRITE_VIOLATION", "SACRED_PATH_ACCESS")
            occurred: True if threat materialised, False if it was a false positive
        """
        now = datetime.now(UTC).isoformat()
        conn = sqlite3.connect(self.perf_db)
        try:
            # Upsert: insert with priors if not exists, then update
            conn.execute(
                """
                INSERT INTO threat_weights (threat_type, alpha, beta, total_observations, last_updated)
                VALUES (?, 1.0, 1.0, 0, ?)
                ON CONFLICT(threat_type) DO NOTHING
                """,
                (threat_type, now),
            )
            if occurred:
                conn.execute(
                    """
                    UPDATE threat_weights
                    SET alpha = alpha + 1,
                        total_observations = total_observations + 1,
                        last_updated = ?
                    WHERE threat_type = ?
                    """,
                    (now, threat_type),
                )
            else:
                conn.execute(
                    """
                    UPDATE threat_weights
                    SET beta = beta + 1,
                        total_observations = total_observations + 1,
                        last_updated = ?
                    WHERE threat_type = ?
                    """,
                    (now, threat_type),
                )
            conn.commit()
        finally:
            conn.close()

    def predict_threat_likelihood(self, threat_type: str) -> float:
        """Return MAP estimate: alpha / (alpha + beta) for the given threat type.

        Returns 0.5 (uniform prior) if no data for this threat type.
        """
        conn = sqlite3.connect(self.perf_db)
        try:
            row = conn.execute(
                "SELECT alpha, beta FROM threat_weights WHERE threat_type = ?",
                (threat_type,),
            ).fetchone()
        finally:
            conn.close()

        if row is None:
            return 0.5  # uniform prior — no data yet
        alpha, beta = row
        return alpha / (alpha + beta)

    def get_all_threat_weights(self) -> dict[str, dict]:
        """Return all threat types with their current alpha, beta, probability.

        Returns:
            {"WRITE_VIOLATION": {"alpha": 3.0, "beta": 2.0, "p": 0.6, "n": 5}, ...}
        """
        conn = sqlite3.connect(self.perf_db)
        try:
            rows = conn.execute(
                "SELECT threat_type, alpha, beta, total_observations FROM threat_weights"
            ).fetchall()
        finally:
            conn.close()

        result: dict[str, dict] = {}
        for threat_type, alpha, beta, n in rows:
            result[threat_type] = {
                "alpha": alpha,
                "beta": beta,
                "p": alpha / (alpha + beta),
                "n": n,
            }
        return result

    def ingest_from_audit_ledger(self, db_path: str, lookback_days: int = 30) -> int:
        """Read recent audit records and update threat weights automatically.

        Reads the audit_log table from the given db_path (the AuditLedger DB).
        Treats result='BLOCKED' or result='DENIED' as occurred=True,
        result='ALLOWED' or result='SUCCESS' as occurred=False.
        Uses action column as threat_type.

        Args:
            db_path: path to the AuditLedger SQLite database
            lookback_days: how many days back to read (default 30)

        Returns:
            Number of records processed.
        """
        import time

        cutoff = time.time() - lookback_days * 86400
        count = 0

        src_conn = sqlite3.connect(db_path)
        try:
            rows = src_conn.execute(
                "SELECT action, result FROM audit_log WHERE timestamp >= ?",
                (cutoff,),
            ).fetchall()
        except sqlite3.OperationalError as exc:
            _log.warning("ingest_from_audit_ledger: query failed: %s", exc)
            src_conn.close()
            return 0
        finally:
            src_conn.close()

        for action, result in rows:
            occurred = result.upper() in ("BLOCKED", "DENIED")
            if result.upper() in ("BLOCKED", "DENIED", "ALLOWED", "SUCCESS"):
                self.update_threat_weights(str(action), occurred)
                count += 1

        _log.info("ingest_from_audit_ledger: processed %d records from %s", count, db_path)
        return count


# ---------------------------------------------------------------------------
# Module-level singleton
# ---------------------------------------------------------------------------
BayesUpdater = BayesianUpdater()
