from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Authority: organs/D-Memory/AGENTS.md
Layer: L3
Domain: D-Memory
Summary: "CRDT engine — vector clock comparison, Lamport merge, reputation-based conflict resolution, and distributed sync operations."
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Crdt Engine ≡ Engine
# 内涵 ≝ {Crdt, Engine}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, CrdtEngine)}
# 功能 ⊢ {Crdt_Engine, Init_Crdt, Validate_Engine}
# =============================================================================



import json
import logging
import os
import time
import uuid
from collections.abc import Callable
from typing import Any

_log = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Pure functions: vector clock operations
# ---------------------------------------------------------------------------


def parse_vector_clock(
    raw: object, cached_loader: Callable[[str], dict[str, object]] | None = None
) -> dict[str, object]:
    """Parse a vector clock from metadata value (dict, JSON string, or None)."""
    if isinstance(raw, dict):
        return raw
    if isinstance(raw, str):
        try:
            return cached_loader(raw) if cached_loader else json.loads(raw)
        except (json.JSONDecodeError, ValueError):
            _log.warning("[CRDT] Invalid JSON vector_clock: %s", raw[:50])
            return {}
    return {}


def compare_clocks(in_vc: dict, ex_vc: dict) -> tuple[bool, bool]:
    """Compare two vector clocks.

    Returns:
        (in_dominates, ex_dominates) — True if one strictly dominates the other.
    """
    all_keys = set(in_vc.keys()) | set(ex_vc.keys())
    in_dominates = all(in_vc.get(k, 0) >= ex_vc.get(k, 0) for k in all_keys) and any(
        in_vc.get(k, 0) > ex_vc.get(k, 0) for k in all_keys
    )
    ex_dominates = all(ex_vc.get(k, 0) >= in_vc.get(k, 0) for k in all_keys) and any(
        ex_vc.get(k, 0) > in_vc.get(k, 0) for k in all_keys
    )
    return in_dominates, ex_dominates


def should_apply_update(
    in_vc: dict,
    ex_vc: dict,
    in_lamport: int,
    ex_lamport: int,
    in_importance: float,
    ex_importance: float,
    in_node_id: str,
    ex_node_id: str | None,
    reputation_ledger: object | None = None,
) -> bool:
    """CRDT conflict resolution: determine if incoming update wins."""
    in_dominates, ex_dominates = compare_clocks(in_vc, ex_vc)

    if in_dominates:
        return True
    if ex_dominates:
        return False

    # Concurrent conflict — arbitrate
    if in_lamport > ex_lamport:
        return True
    if in_lamport < ex_lamport:
        return False

    # Equal lamport — compare importance
    if in_importance > ex_importance:
        return True
    if in_importance < ex_importance:
        return False

    # Equal importance — compare reputation
    in_rep = reputation_ledger.get_reputation(in_node_id) if reputation_ledger else 0.5
    ex_rep = reputation_ledger.get_reputation(ex_node_id) if reputation_ledger else 0.5
    if in_rep > ex_rep:
        return True
    if in_rep < ex_rep:
        return False

    # LWW tiebreaker: node ID sort to prevent oscillation
    return in_node_id > str(ex_node_id)


def merge_clocks(in_vc: dict, ex_vc: dict) -> dict:
    """Merge two vector clocks (element-wise max)."""
    all_keys = set(in_vc.keys()) | set(ex_vc.keys())
    return {k: max(in_vc.get(k, 0), ex_vc.get(k, 0)) for k in all_keys}


# ---------------------------------------------------------------------------
# CRDTEngine: sync operations backed by storage
# ---------------------------------------------------------------------------


class CRDTEngine:
    """CRDT sync operations for distributed FactGraph replication."""

    def __init__(self, storage: object, vc_cache: dict[str, object], edge_cache: object) -> None:
        self._storage = storage
        self._vc_cache = vc_cache
        self._edge_cache = edge_cache

    def get_diff(self, params: dict[str, Any]) -> dict[str, Any]:
        """[RFC-015] Return facts updated since a given timestamp or Lamport clock."""
        since_ts = params.get("since_timestamp", 0.0)
        since_lamport = params.get("since_lamport", 0)

        sql = """
            SELECT id, sub, pred, obj, metadata, timestamp, importance,
                   vector_clock, lamport_clock, source_node_id
            FROM fact_triples
            WHERE timestamp > ? OR lamport_clock > ?
        """
        with self._storage.execute("SELECT 1").connection as conn:
            cursor = conn.execute(sql, (since_ts, since_lamport))
            facts = []
            for row in cursor.fetchall():
                meta = json.loads(row["metadata"]) if row["metadata"] else {}
                if meta.get("visibility") == "local":
                    continue
                facts.append(
                    {
                        "id": row["id"],
                        "sub": row["sub"],
                        "pred": row["pred"],
                        "obj": row["obj"],
                        "metadata": meta,
                        "timestamp": row["timestamp"],
                        "importance": row["importance"],
                        "vector_clock": json.loads(row["vector_clock"])
                        if row["vector_clock"]
                        else {},
                        "lamport_clock": row["lamport_clock"],
                        "source_node_id": row["source_node_id"],
                    }
                )

        return {
            "status": "success",
            "facts": facts,
            "count": len(facts),
            "current_timestamp": time.time(),
            "max_lamport": max(f["lamport_clock"] for f in facts) if facts else since_lamport,
        }

    def apply_sync(
        self, params: dict[str, Any], add_facts_fn: Callable[..., object]
    ) -> dict[str, Any]:
        """[RFC-015] Apply remote sync data using CRDT LWW merge."""
        remote_facts = params.get("facts", [])
        if not remote_facts:
            return {"status": "success", "applied_count": 0}

        facts_to_add = []
        applied = 0
        for rf in remote_facts:
            facts_to_add.append((rf["sub"], rf["pred"], rf["obj"], rf.get("metadata")))
            applied += 1

        if facts_to_add:
            add_facts_fn(facts_to_add, _remote_sync=True)

        self._edge_cache.invalidate_pattern("fact:")
        return {"status": "success", "applied_count": applied, "skipped_count": 0}

    def generate_sync_snapshot(self, since_timestamp: float | None = None) -> dict[str, Any]:
        """Generate a knowledge sync snapshot for distributed replication."""
        with self._storage.execute("SELECT 1").connection as conn:
            if since_timestamp:
                cursor = conn.execute(
                    """SELECT id, sub, pred, obj, metadata, vector_clock,
                              lamport_clock, source_node_id, importance, timestamp
                       FROM fact_triples WHERE timestamp >= ? ORDER BY timestamp ASC""",
                    (since_timestamp,),
                )
            else:
                cursor = conn.execute(
                    """SELECT id, sub, pred, obj, metadata, vector_clock,
                              lamport_clock, source_node_id, importance, timestamp
                       FROM fact_triples ORDER BY timestamp ASC"""
                )
            facts = [dict(row) for row in cursor.fetchall()]

        return {
            "snapshot_metadata": {
                "snapshot_id": str(uuid.uuid4()),
                "generated_at": time.time(),
                "node_id": os.environ.get("BOS_NODE_ID", "local"),
                "fact_count": len(facts),
                "since_timestamp": since_timestamp,
            },
            "facts": facts,
        }

    def merge_remote_snapshot(
        self, remote_snapshot: dict[str, Any], add_facts_fn: Callable[..., object]
    ) -> dict[str, Any]:
        """Merge a remote snapshot using CRDT conflict resolution."""
        metadata = remote_snapshot.get("snapshot_metadata", {})
        remote_facts = remote_snapshot.get("facts", [])
        remote_node_id = metadata.get("node_id", "remote")

        facts_to_sync = []
        for fact in remote_facts:
            facts_to_sync.append(
                (
                    fact["sub"],
                    fact["pred"],
                    fact["obj"],
                    {
                        "vector_clock": fact.get("vector_clock", "{}"),
                        "lamport_clock": fact.get("lamport_clock", 0),
                        "source_node_id": fact.get("source_node_id", remote_node_id),
                        "importance": fact.get("importance", 1.0),
                    },
                )
            )

        try:
            merged_ids = add_facts_fn(facts_to_sync, _remote_sync=True)
            sync_log_id = str(uuid.uuid4())
            _log.info(
                "[FactGraph] Merged remote snapshot from %s: %d facts processed",
                remote_node_id,
                len(merged_ids),
            )
            self._edge_cache.invalidate_pattern("fact:")
            return {
                "sync_id": sync_log_id,
                "applied_count": len(merged_ids),
                "conflict_count": 0,
                "skipped_count": 0,
                "source_node": remote_node_id,
            }
        except Exception as e:  # noqa: BLE001
            _log.error("[FactGraph] Remote snapshot merge failed: %s", e)
            return {
                "sync_id": str(uuid.uuid4()),
                "applied_count": 0,
                "conflict_count": 0,
                "skipped_count": len(remote_facts),
                "error": str(e),
            }

    def get_sync_conflicts(self, limit: int = 100) -> list[dict[str, Any]]:
        """Get sync conflict log (reserved for future use)."""
        return []

    def get_sync_status(self) -> dict[str, Any]:
        """Get current sync status with node contribution stats."""
        with self._storage.execute("SELECT 1").connection as conn:
            stats = conn.execute(
                """SELECT COUNT(*) as total_facts,
                          COUNT(DISTINCT source_node_id) as node_count,
                          MIN(timestamp) as oldest_timestamp,
                          MAX(timestamp) as newest_timestamp
                   FROM fact_triples"""
            ).fetchone()

            node_contributions = [
                {"node_id": row["source_node_id"], "fact_count": row["fact_count"]}
                for row in conn.execute(
                    """SELECT source_node_id, COUNT(*) as fact_count
                       FROM fact_triples GROUP BY source_node_id
                       ORDER BY fact_count DESC"""
                ).fetchall()
            ]

        return {
            "current_node": os.environ.get("BOS_NODE_ID", "local"),
            "total_facts": stats["total_facts"],
            "contributing_nodes": stats["node_count"],
            "oldest_fact_timestamp": stats["oldest_timestamp"],
            "newest_fact_timestamp": stats["newest_timestamp"],
            "node_contributions": node_contributions,
        }
