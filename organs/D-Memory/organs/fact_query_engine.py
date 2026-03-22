"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Authority: organs/D-Memory/AGENTS.md
Layer: L3
Domain: D-Memory
Summary: "Fact query engine — pattern matching, recursive CTE traversal, causal queries, freshness scoring."
---
"""

from __future__ import annotations

import logging
import time
from typing import Any

from .storage_dal import SQLiteError

_log = logging.getLogger(__name__)


class FactQueryEngine:
    """Read-only query operations over the fact triple store."""

    def __init__(self, storage, edge_cache):
        self._storage = storage
        self._edge_cache = edge_cache

    def query(
        self, sub: str | None = None, pred: str | None = None, obj: str | None = None
    ) -> list[dict[str, Any]]:
        """[TRK-015] Pattern-matching query with edge caching."""
        cache_key = f"fact:{sub}:{pred}:{obj}"
        cached_result = self._edge_cache.get(cache_key)
        if cached_result is not None:
            return cached_result

        conditions: list[str] = []
        params: list[str] = []
        if sub:
            conditions.append("sub = ?")
            params.append(sub)
        if pred:
            conditions.append("pred = ?")
            params.append(pred)
        if obj:
            conditions.append("obj = ?")
            params.append(obj)

        where_clause = " WHERE " + " AND ".join(conditions) if conditions else ""
        sql = (
            "SELECT id, sub, pred, obj, metadata, timestamp, importance, "
            "vector_clock, lamport_clock, source_node_id "
            f"FROM fact_triples{where_clause}"
        )

        with self._storage.execute("SELECT 1").connection as conn:
            cursor = conn.execute(sql, params)
            result = [
                {
                    "id": row["id"],
                    "sub": row["sub"],
                    "pred": row["pred"],
                    "obj": row["obj"],
                    "metadata": row["metadata"],
                    "timestamp": row["timestamp"],
                    "importance": row["importance"],
                    "vector_clock": row["vector_clock"] if row["vector_clock"] else "{}",
                    "lamport_clock": row["lamport_clock"],
                    "source_node_id": row["source_node_id"],
                }
                for row in cursor.fetchall()
            ]

        self._edge_cache.set(cache_key, result, ttl=300.0)
        return result

    def query_stream(
        self,
        sub: str | None = None,
        pred: str | None = None,
        obj: str | None = None,
        batch_size: int = 1000,
    ):
        """[RFC-030] Memory-safe streaming query via generator."""
        conditions: list[str] = []
        params: list[str] = []
        if sub:
            conditions.append("sub = ?")
            params.append(sub)
        if pred:
            conditions.append("pred = ?")
            params.append(pred)
        if obj:
            conditions.append("obj = ?")
            params.append(obj)

        where_clause = " WHERE " + " AND ".join(conditions) if conditions else ""
        sql = (
            "SELECT id, sub, pred, obj, metadata, timestamp, importance, "
            "vector_clock, lamport_clock, source_node_id "
            f"FROM fact_triples{where_clause}"
        )

        with self._storage.execute("SELECT 1").connection as conn:
            cursor = conn.cursor()
            cursor.execute(sql, params)
            while True:
                rows = cursor.fetchmany(batch_size)
                if not rows:
                    break
                for row in rows:
                    yield {
                        "id": row["id"],
                        "sub": row["sub"],
                        "pred": row["pred"],
                        "obj": row["obj"],
                        "metadata": row["metadata"],
                        "timestamp": row["timestamp"],
                        "importance": row["importance"],
                        "vector_clock": row["vector_clock"] if row["vector_clock"] else "{}",
                        "lamport_clock": row["lamport_clock"],
                        "source_node_id": row["source_node_id"],
                    }

    def recursive_query(
        self, start_node: str, max_depth: int = 5, direction: str = "forward"
    ) -> list[dict[str, Any]]:
        """深度递归查询：追踪关联链路 (CTE 实现)"""
        if direction == "backward":
            anchor_col = "obj"
            join_clause = "ft.obj = gs.sub"
        else:
            anchor_col = "sub"
            join_clause = "ft.sub = gs.obj"

        sql = f"""
        WITH RECURSIVE graph_search(depth, sub, pred, obj, path) AS (
            SELECT 1, sub, pred, obj,
                   CASE
                     WHEN '{direction}' == 'backward' THEN obj || '<-' || sub
                     ELSE sub || '->' || obj
                   END
            FROM fact_triples
            WHERE {anchor_col} = ?
            UNION ALL
            SELECT gs.depth + 1, ft.sub, ft.pred, ft.obj,
                   CASE
                     WHEN '{direction}' == 'backward' THEN gs.path || '<-' || ft.sub
                     ELSE gs.path || '->' || ft.obj
                   END
            FROM fact_triples ft
            JOIN graph_search gs ON {join_clause}
            WHERE gs.depth < ?
        )
        SELECT * FROM graph_search;
        """
        with self._storage.execute("SELECT 1").connection as conn:
            cursor = conn.execute(sql, (start_node, max_depth))
            return [dict(row) for row in cursor.fetchall()]

    def causal_query(self, start_node: str, max_depth: int = 5) -> list[dict[str, Any]]:
        """[REQ-L1] Causal chain recursive query prioritizing causal predicates."""
        causal_preds = "('results_in', 'caused_by', 'leads_to', 'produces', 'triggers')"
        sql = f"""
        WITH RECURSIVE causal_chain(depth, sub, pred, obj, path, score) AS (
            SELECT 1, sub, pred, obj, sub || '->' || obj,
                   CASE WHEN pred IN {causal_preds} THEN 1.0 ELSE 0.5 END
            FROM fact_triples
            WHERE sub = ?
            UNION ALL
            SELECT cc.depth + 1, ft.sub, ft.pred, ft.obj, cc.path || '->' || ft.obj,
                   cc.score + CASE WHEN ft.pred IN {causal_preds} THEN 1.0 ELSE 0.5 END
            FROM fact_triples ft
            JOIN causal_chain cc ON ft.sub = cc.obj
            WHERE cc.depth < ?
        )
        SELECT * FROM causal_chain ORDER BY score DESC, depth ASC;
        """
        with self._storage.execute("SELECT 1").connection as conn:
            cursor = conn.execute(sql, (start_node, max_depth))
            return [dict(row) for row in cursor.fetchall()]

    def compute_freshness_score(self, fact_id: str) -> float:
        """计算单个事实的新鲜度分数 (0.0 - 1.0)"""
        with self._storage.execute("SELECT 1").connection as conn:
            row = conn.execute(
                "SELECT timestamp, importance, access_count FROM fact_triples WHERE id = ?",
                (fact_id,),
            ).fetchone()
            if not row:
                return 0.0

        now = time.time()
        age_days = (now - row["timestamp"]) / 86400
        half_life = 30 * row["importance"]
        time_decay = 2.0 ** (-age_days / half_life)
        access_bonus = min(0.3, 0.1 * (1 + row["access_count"]) ** 0.3)
        return max(0.0, min(1.0, time_decay + access_bonus))

    def apply_freshness_decay(
        self, threshold_days: int = 90, decay_factor: float = 0.5
    ) -> dict[str, int]:
        """批量应用新鲜度衰减, 降低陈旧事实的重要性."""
        threshold_timestamp = time.time() - (threshold_days * 86400)

        with self._storage.execute("SELECT 1").connection as conn:
            conn.execute("BEGIN TRANSACTION")
            try:
                cursor = conn.execute(
                    "SELECT id, importance, access_count FROM fact_triples "
                    "WHERE timestamp < ? AND access_count < 5",
                    (threshold_timestamp,),
                )
                stale_facts = cursor.fetchall()
                updated = 0
                skipped = 0

                for fact in stale_facts:
                    new_importance = max(0.1, fact["importance"] * decay_factor)
                    conn.execute(
                        "UPDATE fact_triples SET importance = ? WHERE id = ?",
                        (new_importance, fact["id"]),
                    )
                    updated += 1

                conn.commit()
                _log.info(
                    "[FactGraph] Applied freshness decay: %d updated, %d skipped", updated, skipped
                )
                return {"updated_count": updated, "skipped_count": skipped}
            except SQLiteError as e:
                conn.rollback()
                _log.error("[FactGraph] Freshness decay failed: %s", e)
                raise

    def query_by_freshness(
        self, min_freshness: float = 0.5, limit: int = 100
    ) -> list[dict[str, Any]]:
        """按新鲜度查询事实, 返回新鲜度高于阈值的事实."""
        with self._storage.execute("SELECT 1").connection as conn:
            cursor = conn.execute(
                "SELECT id, sub, pred, obj, metadata, timestamp, importance, access_count "
                "FROM fact_triples ORDER BY timestamp DESC LIMIT ?",
                (limit * 2,),
            )
            candidates = cursor.fetchall()

        results = []
        for row in candidates:
            freshness = self.compute_freshness_score(row["id"])
            if freshness >= min_freshness:
                results.append(
                    {
                        "id": row["id"],
                        "sub": row["sub"],
                        "pred": row["pred"],
                        "obj": row["obj"],
                        "metadata": row["metadata"],
                        "timestamp": row["timestamp"],
                        "importance": row["importance"],
                        "freshness_score": round(freshness, 3),
                    }
                )
                if len(results) >= limit:
                    break

        results.sort(key=lambda x: x["freshness_score"], reverse=True)
        return results

    def get_knowledge_digest(self) -> dict[str, Any]:
        """[RFC-015] Return a vector-fingerprint knowledge digest."""
        import os

        import numpy as np

        with self._storage.execute("SELECT 1").connection as conn:
            rows = conn.execute("SELECT embedding FROM fact_embeddings").fetchall()
            if not rows:
                fingerprint: list = []
            else:
                embeddings = [np.frombuffer(row["embedding"], dtype=np.float32) for row in rows]
                fingerprint = np.mean(embeddings, axis=0).tolist()

            stats = conn.execute(
                "SELECT COUNT(*) as total_count, MAX(timestamp) as last_updated, "
                "MAX(lamport_clock) as max_lamport FROM fact_triples"
            ).fetchone()

        return {
            "status": "success",
            "node_id": os.environ.get("BOS_NODE_ID", "local"),
            "fingerprint": fingerprint,
            "stats": {
                "total_count": stats["total_count"],
                "last_updated": stats["last_updated"],
                "max_lamport": stats["max_lamport"],
            },
        }

    def get_cache_stats(self) -> dict[str, Any]:
        """[TRK-015] Return edge cache statistics."""
        return self._edge_cache.get_stats()
