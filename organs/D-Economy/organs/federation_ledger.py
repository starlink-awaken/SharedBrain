# ---
# domain: D-Economy
# layer: organ
# status: active
# ---
from __future__ import annotations

import sqlite3
import threading
import time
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


class FederationLedger(BaseMembrane):
    """Cross-node economic ledger for federation EU transfers."""

    def __init__(self, db_path: str | None = None):
        super().__init__(metadata_path="D-Economy/organs/federation_ledger.py")
        self._db_path = db_path or ":memory:"
        self._lock = threading.Lock()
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
            return row["balance"] if row else None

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
