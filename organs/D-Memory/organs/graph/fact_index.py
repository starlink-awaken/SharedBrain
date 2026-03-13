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
import sqlite3

from .closure_table_index import ClosureTableIndex

try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):
    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args, **kwargs): pass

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
        self._conn: sqlite3.Connection | None = None
        self._init_schema()

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _conn_(self) -> sqlite3.Connection:
        # Share the same underlying SQLite file/connection as the graph index
        # by re-using the graph's internal connection handle.
        return self._graph._conn_()  # type: ignore[protected-access]

    def _init_schema(self) -> None:
        conn = self._conn_()
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS facts (
                fact_id  TEXT PRIMARY KEY,
                content  TEXT NOT NULL DEFAULT '',
                metadata TEXT NOT NULL DEFAULT '{}'
            );
            """
        )
        conn.commit()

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
        conn = self._conn_()
        meta_json = json.dumps(metadata or {})
        conn.execute(
            "INSERT OR REPLACE INTO facts (fact_id, content, metadata) VALUES (?, ?, ?)",
            (fact_id, content, meta_json),
        )
        conn.commit()
        self._graph.add_node(fact_id, parent_id=parent_fact_id)

    # ------------------------------------------------------------------
    # Query API
    # ------------------------------------------------------------------

    def retrieve_fact(self, fact_id: str) -> dict | None:
        """Return fact dict with keys: fact_id, content, metadata, ancestors."""
        conn = self._conn_()
        row = conn.execute(
            "SELECT fact_id, content, metadata FROM facts WHERE fact_id = ?",
            (fact_id,),
        ).fetchone()
        if row is None:
            return None
        ancestors = self._graph.get_ancestors(fact_id)
        return {
            "fact_id": row[0],
            "content": row[1],
            "metadata": json.loads(row[2]),
            "ancestors": ancestors,
        }

    def get_related_facts(self, fact_id: str, depth: int = 2) -> list[dict]:
        """Return facts reachable within *depth* hops (ancestors + descendants)."""
        conn = self._conn_()
        # Collect all node IDs within depth from this fact
        related_ids: set[str] = set()

        # Descendants up to depth
        desc_rows = conn.execute(
            """
            SELECT descendant FROM closure
            WHERE  ancestor = ? AND depth > 0 AND depth <= ?
            """,
            (fact_id, depth),
        ).fetchall()
        related_ids.update(r[0] for r in desc_rows)

        # Ancestors up to depth
        anc_rows = conn.execute(
            """
            SELECT ancestor FROM closure
            WHERE  descendant = ? AND depth > 0 AND depth <= ?
            """,
            (fact_id, depth),
        ).fetchall()
        related_ids.update(r[0] for r in anc_rows)

        if not related_ids:
            return []

        placeholders = ",".join("?" * len(related_ids))
        fact_rows = conn.execute(
            f"SELECT fact_id, content, metadata FROM facts WHERE fact_id IN ({placeholders})",
            list(related_ids),
        ).fetchall()

        results = []
        for row in fact_rows:
            results.append(
                {
                    "fact_id": row[0],
                    "content": row[1],
                    "metadata": json.loads(row[2]),
                }
            )
        return results

    def search_facts(self, query: str) -> list[dict]:
        """Simple substring search on fact content (case-insensitive)."""
        conn = self._conn_()
        rows = conn.execute(
            "SELECT fact_id, content, metadata FROM facts WHERE LOWER(content) LIKE ?",
            (f"%{query.lower()}%",),
        ).fetchall()
        return [
            {"fact_id": r[0], "content": r[1], "metadata": json.loads(r[2])}
            for r in rows
        ]

    def fact_count(self) -> int:
        conn = self._conn_()
        row = conn.execute("SELECT COUNT(*) FROM facts").fetchone()
        return row[0] if row else 0

    def close(self) -> None:
        self._graph.close()
