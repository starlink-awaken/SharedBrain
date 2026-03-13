"""
---
Type: organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Authority: organs/D-Economy/AGENTS.md
Layer: L3
Summary: 'Cross-node EU accounting — tracks EU transfers between federation nodes via SQLite.'
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Federation Ledger ≡ Ledger
# 内涵 ≝ {Federation, Ledger, EU}
# 外延 ≝ {e | e ∈ D-Economy ∧ implements(e, FederationLedger)}
# 功能 ⊢ {Record_Transfer, Get_Balance, Get_Transfers}
# =============================================================================
import logging
import sqlite3
import time
import uuid
from dataclasses import dataclass
from pathlib import Path

try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
except ImportError:
    try:
        from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
    except ImportError:
        BaseMembrane = object  # type: ignore[misc,assignment]

_log = logging.getLogger(__name__)

__all__ = ["FederationTransfer", "FederationLedger"]


@dataclass
class FederationTransfer:
    """A single EU transfer record between two federation nodes."""

    transfer_id: str
    from_node_id: str
    to_node_id: str
    eu_amount: float
    task_id: str
    timestamp: float


_CREATE_TABLE = """
CREATE TABLE IF NOT EXISTS federation_transfers (
    transfer_id  TEXT PRIMARY KEY,
    from_node_id TEXT NOT NULL,
    to_node_id   TEXT NOT NULL,
    eu_amount    REAL NOT NULL,
    task_id      TEXT NOT NULL,
    timestamp    REAL NOT NULL
);
"""

_INSERT = """
INSERT INTO federation_transfers
    (transfer_id, from_node_id, to_node_id, eu_amount, task_id, timestamp)
VALUES (?, ?, ?, ?, ?, ?);
"""

_SELECT_ALL = """
SELECT transfer_id, from_node_id, to_node_id, eu_amount, task_id, timestamp
FROM federation_transfers
ORDER BY timestamp;
"""

_SELECT_BY_NODE = """
SELECT transfer_id, from_node_id, to_node_id, eu_amount, task_id, timestamp
FROM federation_transfers
WHERE from_node_id = ? OR to_node_id = ?
ORDER BY timestamp;
"""


class FederationLedger(BaseMembrane):
    """Records EU transfers for cross-node task execution.

    Backed by SQLite for durability and atomic writes. The database file is
    created on first use; the schema is auto-migrated via ``CREATE TABLE IF
    NOT EXISTS``.
    """

    def __init__(self, db_path: str = "data/db/core/federation.db") -> None:
        super().__init__(metadata_path="D-Economy/organs/federation_ledger.py")
        self.db_path = db_path
        self._db_path = Path(db_path)
        self._db_path.parent.mkdir(parents=True, exist_ok=True)
        self._conn: sqlite3.Connection = sqlite3.connect(db_path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA journal_mode=WAL;")
        self._conn.execute(_CREATE_TABLE)
        self._conn.commit()

    def close(self) -> None:
        self._conn.close()

    def __del__(self) -> None:
        try:
            self.close()
        except sqlite3.Error:
            pass

    # ── Public API ────────────────────────────────────────────────────────────

    def record_transfer(self, transfer: FederationTransfer) -> None:
        """Persist a federation EU transfer atomically.

        Parameters
        ----------
        transfer:
            The ``FederationTransfer`` to record. ``transfer_id`` must be
            unique; duplicate inserts will raise ``sqlite3.IntegrityError``.
        """
        self._conn.execute(
            _INSERT,
            (
                transfer.transfer_id,
                transfer.from_node_id,
                transfer.to_node_id,
                transfer.eu_amount,
                transfer.task_id,
                transfer.timestamp,
            ),
        )
        self._conn.commit()
        _log.debug(
            "FederationLedger: recorded transfer %s — %s → %s %.2f EU",
            transfer.transfer_id,
            transfer.from_node_id,
            transfer.to_node_id,
            transfer.eu_amount,
        )

    def get_balance(self, node_id: str) -> float:
        """Return net EU balance for *node_id* (received − sent).

        A positive balance means the node has received more EU than it sent.
        """
        cursor = self._conn.execute(
            """
            SELECT
                COALESCE(SUM(CASE WHEN to_node_id   = ? THEN eu_amount ELSE 0 END), 0.0)
              - COALESCE(SUM(CASE WHEN from_node_id = ? THEN eu_amount ELSE 0 END), 0.0)
            AS net
            FROM federation_transfers
            WHERE from_node_id = ? OR to_node_id = ?;
            """,
            (node_id, node_id, node_id, node_id),
        )
        row = cursor.fetchone()
        return float(row[0]) if row else 0.0

    def get_transfers(self, node_id: str | None = None) -> list[FederationTransfer]:
        """Return all transfers, optionally filtered to those involving *node_id*.

        Parameters
        ----------
        node_id:
            If provided, only transfers where ``from_node_id`` or
            ``to_node_id`` matches are returned.
        """
        if node_id is None:
            rows = self._conn.execute(_SELECT_ALL).fetchall()
        else:
            rows = self._conn.execute(_SELECT_BY_NODE, (node_id, node_id)).fetchall()

        return [
            FederationTransfer(
                transfer_id=row["transfer_id"],
                from_node_id=row["from_node_id"],
                to_node_id=row["to_node_id"],
                eu_amount=row["eu_amount"],
                task_id=row["task_id"],
                timestamp=row["timestamp"],
            )
            for row in rows
        ]

    # ── Factory helpers ───────────────────────────────────────────────────────

    @staticmethod
    def make_transfer(
        from_node_id: str,
        to_node_id: str,
        eu_amount: float,
        task_id: str,
        *,
        transfer_id: str | None = None,
        timestamp: float | None = None,
    ) -> FederationTransfer:
        """Convenience factory for creating ``FederationTransfer`` instances."""
        return FederationTransfer(
            transfer_id=transfer_id or uuid.uuid4().hex,
            from_node_id=from_node_id,
            to_node_id=to_node_id,
            eu_amount=eu_amount,
            task_id=task_id,
            timestamp=timestamp if timestamp is not None else time.time(),
        )
