# ---
# domain: D-Memory
# layer: organ
# status: active
# ---
from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Summary: 'FactIndex — semantic fact storage with ClosureTableIndex relationship traversal'
Tags:
- memory
- fact-management
- graph
Authority: organs/D-Memory/AGENTS.md
---
"""

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# FactIndex ≡ Module
# 内涵 ≝ {FactStorage, RelationshipTraversal, SemanticSearch}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, FactIndex)}
# 功能 ⊢ {Store_Fact, Retrieve_Fact, Related_Facts, Search_Facts}
# =============================================================================

import json
import logging

from .closure_table_index import ClosureTableIndex

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError as exc:
    raise RuntimeError(
        "FactIndex requires BaseMembrane; refusing to degrade silently "
        "to an in-module stub."
    ) from exc


_log = logging.getLogger(__name__)


class FactIndex(BaseMembrane):
    """Semantic fact storage backed by a ClosureTableIndex for graph traversal.

    Facts are stored in a SQLite ``facts`` table containing:
      - fact_id (TEXT PK)
      - content (TEXT)
      - metadata (TEXT — JSON)

    Hierarchical relationships between facts are managed through an embedded
    :class:`ClosureTableIndex` so ancestor/descendant lookups remain O(1).
    """

    def __init__(self, db_path: str = ":memory:") -> None:
        super().__init__()
        self._db_path = db_path
        self._graph = ClosureTableIndex(db_path=db_path)
        self._db = self._graph._db
        self._init_schema()

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _init_schema(self) -> None:
        self._db.execute(
            """
            CREATE TABLE IF NOT EXISTS facts (
                fact_id  TEXT PRIMARY KEY,
                content  TEXT NOT NULL DEFAULT '',
                metadata TEXT NOT NULL DEFAULT '{}'
            )
            """
        )

    # ------------------------------------------------------------------
    # Mutation API
    # ------------------------------------------------------------------

    def store_fact(
        self,
        fact_id: str,
        content: str,
        parent_fact_id: str | None = None,
        metadata: dict | None = None,
    ) -> None:
        """Persist a fact and register it in the relationship graph."""
        meta_json = json.dumps(metadata or {})
        self._db.execute(
            "INSERT OR REPLACE INTO facts (fact_id, content, metadata) VALUES (?, ?, ?)",
            (fact_id, content, meta_json),
        )
        self._graph.add_node(fact_id, parent_id=parent_fact_id)

    # ------------------------------------------------------------------
    # Query API
    # ------------------------------------------------------------------

    def retrieve_fact(self, fact_id: str) -> dict | None:
        """Return fact dict with keys: fact_id, content, metadata, ancestors."""
        row = self._db.fetch_one(
            "SELECT fact_id, content, metadata FROM facts WHERE fact_id = ?",
            (fact_id,),
        )
        if row is None:
            return None
        ancestors = self._graph.get_ancestors(fact_id)
        return {
            "fact_id": row["fact_id"],
            "content": row["content"],
            "metadata": json.loads(row["metadata"]),
            "ancestors": ancestors,
        }

    def get_related_facts(self, fact_id: str, depth: int = 2) -> list[dict]:
        """Return facts reachable within *depth* hops (ancestors + descendants)."""
        # Collect all node IDs within depth from this fact
        related_ids: set[str] = set()

        # Descendants up to depth
        desc_rows = self._db.fetch_all(
            """
            SELECT descendant FROM closure
            WHERE  ancestor = ? AND depth > 0 AND depth <= ?
            """,
            (fact_id, depth),
        )
        related_ids.update(r["descendant"] for r in desc_rows)

        # Ancestors up to depth
        anc_rows = self._db.fetch_all(
            """
            SELECT ancestor FROM closure
            WHERE  descendant = ? AND depth > 0 AND depth <= ?
            """,
            (fact_id, depth),
        )
        related_ids.update(r["ancestor"] for r in anc_rows)

        if not related_ids:
            return []

        placeholders = ",".join("?" * len(related_ids))
        fact_rows = self._db.fetch_all(
            f"SELECT fact_id, content, metadata FROM facts WHERE fact_id IN ({placeholders})",
            tuple(related_ids),
        )

        results = []
        for row in fact_rows:
            results.append(
                {
                    "fact_id": row["fact_id"],
                    "content": row["content"],
                    "metadata": json.loads(row["metadata"]),
                }
            )
        return results

    def search_facts(self, query: str) -> list[dict]:
        """Simple substring search on fact content (case-insensitive)."""
        rows = self._db.fetch_all(
            "SELECT fact_id, content, metadata FROM facts WHERE LOWER(content) LIKE ?",
            (f"%{query.lower()}%",),
        )
        return [
            {
                "fact_id": r["fact_id"],
                "content": r["content"],
                "metadata": json.loads(r["metadata"]),
            }
            for r in rows
        ]

    def fact_count(self) -> int:
        row = self._db.fetch_one("SELECT COUNT(*) FROM facts")
        return row["COUNT(*)"] if row else 0

    def close(self) -> None:
        self._graph.close()
