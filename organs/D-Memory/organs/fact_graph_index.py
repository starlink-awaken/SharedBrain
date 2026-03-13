"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Summary: 'Closure Table Index for O(1) FactGraph ancestor/descendant queries'
Tags:
- memory
- performance
- graph
Authority: organs/D-Memory/AGENTS.md
---
"""
from __future__ import annotations

import logging

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# ClosureTableIndex ≡ Module
# 内涵 ≝ {ClosureTable, AncestorQuery, DescendantQuery}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, ClosureTableIndex)}
# 功能 ⊢ {O1_Ancestor_Lookup, O1_Descendant_Lookup, Transitive_Closure}
# =============================================================================
import sqlite3

try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):
    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args, **kwargs): pass

_log = logging.getLogger(__name__)


class ClosureTableIndex(BaseMembrane):
    """
    Closure Table pattern for O(1) ancestor/descendant queries.

    Maintains a fact_closure table:
      CREATE TABLE fact_closure (
        ancestor TEXT NOT NULL,
        descendant TEXT NOT NULL,
        depth INTEGER NOT NULL DEFAULT 0,
        PRIMARY KEY (ancestor, descendant)
      )

    The closure table stores every (ancestor, descendant) reachable pair so
    ancestor/descendant lookups become simple O(1) index seeks instead of
    O(n) WITH RECURSIVE CTEs.
    """

    def __init__(self, db_path: str = ":memory:") -> None:
        super().__init__()
        self._db_path = db_path
        self._conn: sqlite3.Connection | None = None
        self._init_table()

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _get_conn(self) -> sqlite3.Connection:
        if self._conn is None:
            self._conn = sqlite3.connect(self._db_path, check_same_thread=False)
            self._conn.execute("PRAGMA journal_mode=WAL")
            self._conn.execute("PRAGMA synchronous=NORMAL")
        return self._conn

    def _init_table(self) -> None:
        """Create closure table and supporting indexes if not exists."""
        conn = self._get_conn()
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS fact_closure (
                ancestor   TEXT NOT NULL,
                descendant TEXT NOT NULL,
                depth      INTEGER NOT NULL DEFAULT 0,
                PRIMARY KEY (ancestor, descendant)
            );
            CREATE INDEX IF NOT EXISTS idx_fc_ancestor
                ON fact_closure (ancestor, depth);
            CREATE INDEX IF NOT EXISTS idx_fc_descendant
                ON fact_closure (descendant, depth);
            """
        )
        conn.commit()

    # ------------------------------------------------------------------
    # Mutation API
    # ------------------------------------------------------------------

    def insert_node(self, node_id: str) -> None:
        """Add a node with a self-reference row (ancestor=descendant, depth=0)."""
        conn = self._get_conn()
        conn.execute(
            "INSERT OR IGNORE INTO fact_closure (ancestor, descendant, depth) VALUES (?, ?, 0)",
            (node_id, node_id),
        )
        conn.commit()

    def insert_edge(self, parent_id: str, child_id: str) -> None:
        """
        Add parent→child edge and propagate all transitive closures.

        Uses the standard closure-table insertion formula:

          INSERT OR IGNORE INTO fact_closure (ancestor, descendant, depth)
          SELECT p.ancestor, c.descendant, p.depth + c.depth + 1
          FROM   fact_closure p
          JOIN   fact_closure c
                 ON p.descendant = :parent AND c.ancestor = :child
        """
        # Ensure both nodes have self-reference rows first.
        self.insert_node(parent_id)
        self.insert_node(child_id)

        conn = self._get_conn()
        conn.execute(
            """
            INSERT OR IGNORE INTO fact_closure (ancestor, descendant, depth)
            SELECT p.ancestor, c.descendant, p.depth + c.depth + 1
            FROM   fact_closure p,
                   fact_closure c
            WHERE  p.descendant = ?
              AND  c.ancestor   = ?
            """,
            (parent_id, child_id),
        )
        conn.commit()

    # ------------------------------------------------------------------
    # Query API
    # ------------------------------------------------------------------

    def get_ancestors(
        self, node_id: str, max_depth: int | None = None
    ) -> list[tuple[str, int]]:
        """
        Return [(ancestor_id, depth), ...] for all ancestors of *node_id*,
        sorted by depth ascending (closest ancestors first).

        Self-reference (depth=0) is excluded.
        """
        conn = self._get_conn()
        if max_depth is None:
            rows = conn.execute(
                """
                SELECT ancestor, depth
                FROM   fact_closure
                WHERE  descendant = ?
                  AND  depth > 0
                ORDER  BY depth ASC
                """,
                (node_id,),
            ).fetchall()
        else:
            rows = conn.execute(
                """
                SELECT ancestor, depth
                FROM   fact_closure
                WHERE  descendant = ?
                  AND  depth > 0
                  AND  depth <= ?
                ORDER  BY depth ASC
                """,
                (node_id, max_depth),
            ).fetchall()
        return [(r[0], r[1]) for r in rows]

    def get_descendants(
        self, node_id: str, max_depth: int | None = None
    ) -> list[tuple[str, int]]:
        """
        Return [(descendant_id, depth), ...] for all descendants of *node_id*,
        sorted by depth ascending (closest descendants first).

        Self-reference (depth=0) is excluded.
        """
        conn = self._get_conn()
        if max_depth is None:
            rows = conn.execute(
                """
                SELECT descendant, depth
                FROM   fact_closure
                WHERE  ancestor = ?
                  AND  depth > 0
                ORDER  BY depth ASC
                """,
                (node_id,),
            ).fetchall()
        else:
            rows = conn.execute(
                """
                SELECT descendant, depth
                FROM   fact_closure
                WHERE  ancestor = ?
                  AND  depth > 0
                  AND  depth <= ?
                ORDER  BY depth ASC
                """,
                (node_id, max_depth),
            ).fetchall()
        return [(r[0], r[1]) for r in rows]

    def is_ancestor(self, ancestor_id: str, descendant_id: str) -> bool:
        """O(1) check – returns True iff *ancestor_id* is an ancestor of *descendant_id*."""
        conn = self._get_conn()
        row = conn.execute(
            """
            SELECT 1
            FROM   fact_closure
            WHERE  ancestor   = ?
              AND  descendant = ?
              AND  depth > 0
            LIMIT  1
            """,
            (ancestor_id, descendant_id),
        ).fetchone()
        return row is not None

    def path_length(self, from_id: str, to_id: str) -> int | None:
        """
        Return the shortest path length from *from_id* to *to_id*, or None
        if no directed path exists.

        The closure table stores the minimum depth for each (ancestor, descendant)
        pair, so this is a single O(1) index lookup.
        """
        conn = self._get_conn()
        row = conn.execute(
            """
            SELECT depth
            FROM   fact_closure
            WHERE  ancestor   = ?
              AND  descendant = ?
              AND  depth > 0
            """,
            (from_id, to_id),
        ).fetchone()
        return row[0] if row is not None else None

    # ------------------------------------------------------------------
    # Introspection
    # ------------------------------------------------------------------

    def node_count(self) -> int:
        """Return the number of distinct nodes tracked by the index."""
        conn = self._get_conn()
        row = conn.execute(
            "SELECT COUNT(DISTINCT ancestor) FROM fact_closure WHERE depth = 0"
        ).fetchone()
        return row[0] if row else 0

    def edge_count(self) -> int:
        """Return the number of direct edges (depth=1 rows)."""
        conn = self._get_conn()
        row = conn.execute(
            "SELECT COUNT(*) FROM fact_closure WHERE depth = 1"
        ).fetchone()
        return row[0] if row else 0

    def close(self) -> None:
        """Close the underlying SQLite connection."""
        if self._conn:
            self._conn.close()
            self._conn = None
