"""
---
Type: Organ
Status: ACTIVE
Version: 0.0.1
Owner: '@Forge'
Layer: L3
Domain: D-Memory
Summary: 'HoloMemoryAPI — unified hot/warm/cold memory facade'
Tags: [memory, holo, api, tiered, p17]
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
from __future__ import annotations

import json
import sqlite3
from contextlib import AbstractContextManager
from pathlib import Path
from typing import Any

from nucleus.Z_Microkernel.utilities.sqlite_utils import managed_connection
from organs.D_Memory.organs.fact_graph import FactGraph
from organs.D_Memory.organs.holo_memory import HoloMemory

try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
except ImportError:
    try:
        from nucleus.Z_Microkernel.gateways.base_membrane import (
            BaseMembrane,  # type: ignore[no-redef]
        )
    except ImportError:
        class BaseMembrane:  # type: ignore[no-redef]
            """Fallback stub when nucleus is not importable."""
            def __init__(self, metadata_path: str = "unknown", **kwargs) -> None:
                pass
            def validate_internal_state(self) -> bool:
                return True


class HoloMemoryAPI(BaseMembrane):
    """Unified facade over hot (HoloMemory), warm (SQLite), and cold (FactGraph)."""

    def __init__(
        self,
        hot_db_path: str | None = None,
        warm_db_path: str | None = None,
        cold_db_path: str | None = None,
    ) -> None:
        super().__init__(metadata_path="organs/D-Memory/organs/holo_memory_api.py")
        self.hot_memory = HoloMemory(hot_db_path)
        self.warm_db_path = warm_db_path or str(self._derive_path(hot_db_path, "warm.db"))
        self.cold_memory = FactGraph(cold_db_path)
        self._init_warm_store()

    @staticmethod
    def _derive_path(base_path: str | None, fallback_name: str) -> Path:
        if base_path:
            return Path(base_path).with_name(fallback_name)
        return Path("data") / "db" / "memory" / fallback_name

    def _warm_connection(self) -> AbstractContextManager[sqlite3.Connection]:
        conn = sqlite3.connect(self.warm_db_path)
        conn.row_factory = sqlite3.Row
        return managed_connection(conn)

    def _init_warm_store(self) -> None:
        warm_path = Path(self.warm_db_path)
        warm_path.parent.mkdir(parents=True, exist_ok=True)
        with self._warm_connection() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS warm_entries (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL,
                    tags TEXT NOT NULL DEFAULT '[]',
                    metadata TEXT NOT NULL DEFAULT '{}'
                )
                """
            )
            conn.commit()

    def store_hot(
        self,
        key: str,
        value: str,
        *,
        importance: float = 0.5,
        tags: list[str] | None = None,
        sacred: bool = False,
    ) -> None:
        self.hot_memory.write(
            key,
            value,
            importance=importance,
            tags=tags or [],
            sacred=sacred,
        )

    def store_warm(
        self,
        key: str,
        value: str,
        *,
        tags: list[str] | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        with self._warm_connection() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO warm_entries (key, value, tags, metadata)
                VALUES (?, ?, ?, ?)
                """,
                (key, value, json.dumps(tags or []), json.dumps(metadata or {})),
            )
            conn.commit()

    def record_fact(
        self,
        subject: str,
        predicate: str,
        object_value: str,
        metadata: dict[str, Any] | None = None,
    ) -> str:
        return self.cold_memory.add_fact(subject, predicate, object_value, metadata)

    def promote_to_warm(self, key: str) -> bool:
        node = self.hot_memory.get_node(key)
        if node is None:
            return False
        self.store_warm(
            key,
            node.value,
            tags=list(node.tags),
            metadata={
                "importance": node.importance,
                "entropy": node.entropy,
                "sacred": node.sacred,
            },
        )
        return True

    def recall(self, key: str) -> dict[str, Any] | None:
        hot_node = self.hot_memory.get_node(key)
        if hot_node is not None:
            return {
                "tier": "hot",
                "key": hot_node.key,
                "value": hot_node.value,
                "tags": list(hot_node.tags),
            }

        with self._warm_connection() as conn:
            row = conn.execute(
                "SELECT key, value, tags, metadata FROM warm_entries WHERE key = ?",
                (key,),
            ).fetchone()
        if row is not None:
            return {
                "tier": "warm",
                "key": row["key"],
                "value": row["value"],
                "tags": json.loads(row["tags"]),
                "metadata": json.loads(row["metadata"]),
            }

        cold_rows = self.cold_memory.query(sub=key) or self.cold_memory.query(obj=key)
        if cold_rows:
            row = cold_rows[0]
            return {
                "tier": "cold",
                "subject": row["sub"],
                "predicate": row["pred"],
                "object": row["obj"],
                "metadata": json.loads(row["metadata"]) if row.get("metadata") else {},
            }
        return None

    def search(self, query: str, limit: int = 10) -> list[dict[str, Any]]:
        query_lower = query.lower()
        hits: list[dict[str, Any]] = []

        with self.hot_memory._wm_lock:  # noqa: SLF001
            for key, node in self.hot_memory._wm.items():  # noqa: SLF001
                haystacks = [key, node.value, " ".join(node.tags)]
                if any(query_lower in part.lower() for part in haystacks):
                    hits.append(
                        {
                            "tier": "hot",
                            "key": key,
                            "value": node.value,
                            "tags": list(node.tags),
                        }
                    )

        with self._warm_connection() as conn:
            warm_rows = conn.execute(
                """
                SELECT key, value, tags, metadata
                FROM warm_entries
                WHERE lower(key) LIKE ? OR lower(value) LIKE ? OR lower(tags) LIKE ?
                LIMIT ?
                """,
                (f"%{query_lower}%", f"%{query_lower}%", f"%{query_lower}%", limit),
            ).fetchall()
        for row in warm_rows:
            hits.append(
                {
                    "tier": "warm",
                    "key": row["key"],
                    "value": row["value"],
                    "tags": json.loads(row["tags"]),
                    "metadata": json.loads(row["metadata"]),
                }
            )

        with self.cold_memory._get_connection() as conn:  # noqa: SLF001
            cold_rows = conn.execute(
                """
                SELECT sub, pred, obj, metadata
                FROM fact_triples
                WHERE lower(sub) LIKE ? OR lower(pred) LIKE ? OR lower(obj) LIKE ?
                LIMIT ?
                """,
                (f"%{query_lower}%", f"%{query_lower}%", f"%{query_lower}%", limit),
            ).fetchall()
        for row in cold_rows:
            hits.append(
                {
                    "tier": "cold",
                    "subject": row["sub"],
                    "predicate": row["pred"],
                    "object": row["obj"],
                    "metadata": json.loads(row["metadata"]) if row["metadata"] else {},
                }
            )

        return hits[: limit * 3]

    def get_stats(self) -> dict[str, int]:
        with self._warm_connection() as conn:
            warm_count = conn.execute("SELECT COUNT(*) FROM warm_entries").fetchone()[0]
        with self.cold_memory._get_connection() as conn:  # noqa: SLF001
            cold_count = conn.execute("SELECT COUNT(*) FROM fact_triples").fetchone()[0]
        hot_count = len(self.hot_memory._wm)  # noqa: SLF001
        return {
            "hot_count": hot_count,
            "warm_count": warm_count,
            "cold_count": cold_count,
            "total_count": hot_count + warm_count + cold_count,
        }

    def health_check(self) -> dict[str, Any]:
        hot_ok = bool(self.hot_memory.health_check())
        with self._warm_connection() as conn:
            conn.execute("SELECT 1").fetchone()
        with self.cold_memory._get_connection() as conn:  # noqa: SLF001
            conn.execute("SELECT 1").fetchone()
        return {
            "status": "healthy" if hot_ok else "degraded",
            "hot_available": hot_ok,
            "warm_available": True,
            "cold_available": True,
            **self.get_stats(),
        }
