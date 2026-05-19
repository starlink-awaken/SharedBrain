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
# Federation Ledger ≡ Module
# 内涵 ≝ {Federation, Ledger}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, FederationLedger)}
# 功能 ⊢ {Federation_Ledger, Init_Federation, Validate_Ledger}
# =============================================================================

# ---
# domain: D-Economy
# layer: organ
# status: active
# ---

import sqlite3
import threading
import time
import uuid
from dataclasses import dataclass, field

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane


@dataclass
class FederationTransaction:
    tx_id: str
    from_node: str
    to_node: str
    amount: float
    currency: str = "EU"
    reason: str = ""
    timestamp: float = field(default_factory=time.time)
    status: str = "pending"  # pending, committed, rejected


@dataclass(frozen=True)
class FederationTransfer:
    transfer_id: str
    from_node_id: str
    to_node_id: str
    eu_amount: float
    task_id: str
    timestamp: float = field(default_factory=time.time)


class FederationLedger(BaseMembrane):
    """Cross-node economic ledger for federation EU transfers."""

    def __init__(self, db_path: str | None = None) -> None:
        super().__init__(metadata_path="D-Economy/organs/federation_ledger.py")
        self._db_path = db_path or ":memory:"
        self._explicit_db_path = db_path is not None
        self._lock = threading.Lock()

        # Create parent directory if needed (for file-based databases)
        if self._explicit_db_path:
            import os
            db_dir = os.path.dirname(self._db_path)
            if db_dir:
                os.makedirs(db_dir, exist_ok=True)

        self._conn = sqlite3.connect(self._db_path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._init_schema()

    def _init_schema(self) -> None:
        self._conn.executescript("""
            CREATE TABLE IF NOT EXISTS node_balances (
                node_id TEXT PRIMARY KEY,
                balance REAL DEFAULT 0.0,
                credit_limit REAL DEFAULT 100.0,
                last_updated REAL
            );
            CREATE TABLE IF NOT EXISTS transactions (
                tx_id TEXT PRIMARY KEY,
                from_node TEXT NOT NULL,
                to_node TEXT NOT NULL,
                amount REAL NOT NULL,
                currency TEXT DEFAULT 'EU',
                reason TEXT DEFAULT '',
                timestamp REAL NOT NULL,
                status TEXT DEFAULT 'pending'
            );
        """)

    def register_node(
        self, node_id: str, initial_balance: float = 100.0, credit_limit: float = 100.0
    ) -> None:
        with self._lock:
            self._conn.execute(
                "INSERT OR REPLACE INTO node_balances (node_id, balance, credit_limit, last_updated) VALUES (?,?,?,?)",
                (node_id, initial_balance, credit_limit, time.time()),
            )
            self._conn.commit()

    def get_balance(self, node_id: str) -> float | None:
        with self._lock:
            row = self._conn.execute(
                "SELECT balance FROM node_balances WHERE node_id = ?", (node_id,)
            ).fetchone()
            if row:
                return row["balance"]

            incoming = self._conn.execute(
                """
                SELECT COALESCE(SUM(amount), 0.0) AS total
                FROM transactions
                WHERE to_node = ? AND status = 'committed'
                """,
                (node_id,),
            ).fetchone()["total"]
            outgoing = self._conn.execute(
                """
                SELECT COALESCE(SUM(amount), 0.0) AS total
                FROM transactions
                WHERE from_node = ? AND status = 'committed'
                """,
                (node_id,),
            ).fetchone()["total"]

            if incoming != 0.0 or outgoing != 0.0 or self._explicit_db_path:
                return incoming - outgoing
            return None

    def transfer(self, tx: FederationTransaction) -> bool:
        with self._lock:
            sender = self._conn.execute(
                "SELECT balance, credit_limit FROM node_balances WHERE node_id = ?", (tx.from_node,)
            ).fetchone()
            if sender is None:
                tx.status = "rejected"
                self._record_tx(tx)
                return False
            available = sender["balance"] + sender["credit_limit"]
            if tx.amount > available:
                tx.status = "rejected"
                self._record_tx(tx)
                return False
            receiver = self._conn.execute(
                "SELECT balance FROM node_balances WHERE node_id = ?", (tx.to_node,)
            ).fetchone()
            if receiver is None:
                tx.status = "rejected"
                self._record_tx(tx)
                return False
            self._conn.execute(
                "UPDATE node_balances SET balance = balance - ?, last_updated = ? WHERE node_id = ?",
                (tx.amount, time.time(), tx.from_node),
            )
            self._conn.execute(
                "UPDATE node_balances SET balance = balance + ?, last_updated = ? WHERE node_id = ?",
                (tx.amount, time.time(), tx.to_node),
            )
            tx.status = "committed"
            self._record_tx(tx)
            self._conn.commit()
            return True

    def get_transaction(self, tx_id: str) -> dict | None:
        with self._lock:
            row = self._conn.execute(
                "SELECT * FROM transactions WHERE tx_id = ?", (tx_id,)
            ).fetchone()
            return dict(row) if row else None

    def get_node_transactions(self, node_id: str, limit: int = 50) -> list[dict]:
        with self._lock:
            rows = self._conn.execute(
                "SELECT * FROM transactions WHERE from_node = ? OR to_node = ? ORDER BY timestamp DESC LIMIT ?",
                (node_id, node_id, limit),
            ).fetchall()
            return [dict(r) for r in rows]

    def get_network_stats(self) -> dict:
        with self._lock:
            node_count = self._conn.execute("SELECT COUNT(*) as c FROM node_balances").fetchone()[
                "c"
            ]
            total_balance = self._conn.execute(
                "SELECT COALESCE(SUM(balance), 0) as s FROM node_balances"
            ).fetchone()["s"]
            tx_count = self._conn.execute(
                "SELECT COUNT(*) as c FROM transactions WHERE status = 'committed'"
            ).fetchone()["c"]
            return {
                "node_count": node_count,
                "total_balance": total_balance,
                "committed_tx_count": tx_count,
            }

    @staticmethod
    def make_transfer(
        from_node_id: str,
        to_node_id: str,
        eu_amount: float,
        task_id: str,
        *,
        transfer_id: str | None = None,
    ) -> FederationTransfer:
        return FederationTransfer(
            transfer_id=transfer_id or str(uuid.uuid4()),
            from_node_id=from_node_id,
            to_node_id=to_node_id,
            eu_amount=eu_amount,
            task_id=task_id,
        )

    def record_transfer(self, transfer: FederationTransfer) -> None:
        with self._lock:
            self._conn.execute(
                """
                INSERT INTO transactions (
                    tx_id, from_node, to_node, amount, currency, reason, timestamp, status
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    transfer.transfer_id,
                    transfer.from_node_id,
                    transfer.to_node_id,
                    transfer.eu_amount,
                    "EU",
                    transfer.task_id,
                    transfer.timestamp,
                    "committed",
                ),
            )
            self._conn.commit()

    def get_transfers(self, node_id: str | None = None) -> list[FederationTransfer]:
        with self._lock:
            if node_id is None:
                rows = self._conn.execute(
                    """
                    SELECT tx_id, from_node, to_node, amount, reason, timestamp
                    FROM transactions
                    WHERE status = 'committed'
                    ORDER BY timestamp ASC
                    """
                ).fetchall()
            else:
                rows = self._conn.execute(
                    """
                    SELECT tx_id, from_node, to_node, amount, reason, timestamp
                    FROM transactions
                    WHERE status = 'committed' AND (from_node = ? OR to_node = ?)
                    ORDER BY timestamp ASC
                    """,
                    (node_id, node_id),
                ).fetchall()

        return [
            FederationTransfer(
                transfer_id=row["tx_id"],
                from_node_id=row["from_node"],
                to_node_id=row["to_node"],
                eu_amount=row["amount"],
                task_id=row["reason"],
                timestamp=row["timestamp"],
            )
            for row in rows
        ]

    def _record_tx(self, tx: FederationTransaction) -> None:
        self._conn.execute(
            "INSERT OR REPLACE INTO transactions (tx_id, from_node, to_node, amount, currency, reason, timestamp, status) VALUES (?,?,?,?,?,?,?,?)",
            (
                tx.tx_id,
                tx.from_node,
                tx.to_node,
                tx.amount,
                tx.currency,
                tx.reason,
                tx.timestamp,
                tx.status,
            ),
        )

    def close(self) -> None:
        self._conn.close()


__all__ = ["FederationLedger", "FederationTransaction", "FederationTransfer"]
