from __future__ import annotations

import contextlib
import json
import logging
import time
from collections.abc import Generator
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
from organs.D_Memory.organs.storage_dal import SQLiteRelationalProvider

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Builder'
Layer: L3
Constraint: "Entities and Relations must be Canonical after fusion"
Summary: "GraphStore - Layer S: Persistent knowledge graph storage"
Tags:
- nks
- structure-graph
- knowledge-graph
Authority: organs/D-Memory/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Graph Store ≡ Module
# 内涵 ≝ {Graph, Store}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, GraphStore)}
# 功能 ⊢ {Graph_Store, Init_Graph, Validate_Store}
# =============================================================================

_log = logging.getLogger(__name__)



@dataclass
class Entity:
    """Represents a knowledge entity in the global graph."""

    entity_id: str  # Canonical entity ID
    name: str  # Canonical entity name
    properties: dict = field(default_factory=dict)
    source_files: list[str] = field(default_factory=list)  # Files contributing to this entity
    merged_from: list[str] = field(default_factory=list)  # Candidate entity IDs merged into this
    is_canonical: bool = True
    created_at: float = field(default_factory=time.time)


@dataclass
class Relation:
    """Represents a relationship between entities in the global graph."""

    relation_id: str
    source_id: str  # Canonical entity ID
    target_id: str  # Canonical entity ID
    relation_type: str
    properties: dict = field(default_factory=dict)
    source_files: list[str] = field(default_factory=list)
    confidence: float = 1.0
    is_canonical: bool = True
    created_at: float = field(default_factory=time.time)


@dataclass
class CandidateEntity:
    """Candidate entity extracted from a source file."""

    entity_id: str  # Local ID within source file
    name: str
    properties: dict = field(default_factory=dict)
    source_file: str = ""
    embedding: list[float] | None = None


@dataclass
class CandidateRelation:
    """Candidate relation extracted from a source file."""

    source_id: str  # Local entity ID
    target_id: str  # Local entity ID
    relation_type: str
    properties: dict = field(default_factory=dict)
    confidence: float = 1.0
    source_file: str = ""


class GraphStore(BaseMembrane):
    """
    GraphStore - Layer S of NKS

    Provides persistent storage for the global knowledge graph.
    Maintains canonical entities and relations, with support for
    candidate extraction and fusion.
    """

    def __init__(self, db_path: str):
        """
        Initialize GraphStore.

        Args:
            db_path: Path to SQLite database
        """
        metadata_path = "organs/D-Memory/organs/nks/graph_store.py"
        super().__init__(metadata_path=metadata_path)

        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()
        self._deduct_metabolic_tax(amount=5.0)

    def _open_connection(self) -> tuple[SQLiteRelationalProvider, Any]:
        """Create a storage_dal-backed database connection with NKS pragmas."""
        provider = SQLiteRelationalProvider(str(self.db_path))
        provider.connect()
        conn = provider._conn
        if conn is None:
            raise RuntimeError(f"failed to open graph store database: {self.db_path}")
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA foreign_keys=ON")
        return provider, conn

    @contextlib.contextmanager
    def _get_connection(self) -> Generator[Any]:
        provider, conn = self._open_connection()
        try:
            yield conn
        finally:
            provider.disconnect()

    def _init_db(self):
        """Initialize database schema."""
        with self._get_connection() as conn:
            # Canonical entities table
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS entities (
                    entity_id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    properties TEXT NOT NULL,
                    source_files TEXT NOT NULL,
                    merged_from TEXT NOT NULL,
                    is_canonical INTEGER NOT NULL DEFAULT 1,
                    created_at REAL NOT NULL
                )
            """
            )

            # Canonical relations table
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS relations (
                    relation_id TEXT PRIMARY KEY,
                    source_id TEXT NOT NULL,
                    target_id TEXT NOT NULL,
                    relation_type TEXT NOT NULL,
                    properties TEXT NOT NULL,
                    source_files TEXT NOT NULL,
                    confidence REAL NOT NULL DEFAULT 1.0,
                    is_canonical INTEGER NOT NULL DEFAULT 1,
                    created_at REAL NOT NULL,
                    FOREIGN KEY (source_id) REFERENCES entities(entity_id) ON DELETE CASCADE,
                    FOREIGN KEY (target_id) REFERENCES entities(entity_id) ON DELETE CASCADE
                )
            """
            )

            # Candidate entities table (for fusion input)
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS candidate_entities (
                    candidate_id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    properties TEXT NOT NULL,
                    source_file TEXT NOT NULL,
                    embedding TEXT,
                    created_at REAL NOT NULL
                )
            """
            )

            # Candidate relations table
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS candidate_relations (
                    candidate_id TEXT PRIMARY KEY,
                    source_id TEXT NOT NULL,
                    target_id TEXT NOT NULL,
                    relation_type TEXT NOT NULL,
                    properties TEXT NOT NULL,
                    confidence REAL NOT NULL DEFAULT 1.0,
                    source_file TEXT NOT NULL,
                    created_at REAL NOT NULL
                )
            """
            )

            # Indexes for efficient querying
            conn.execute("CREATE INDEX IF NOT EXISTS idx_entities_name ON entities(name)")
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_entities_canonical ON entities(is_canonical)"
            )
            conn.execute("CREATE INDEX IF NOT EXISTS idx_relations_source ON relations(source_id)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_relations_target ON relations(target_id)")
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_relations_type ON relations(relation_type)"
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_candidate_entities_file ON candidate_entities(source_file)"
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_candidate_relations_file ON candidate_relations(source_file)"
            )

    @contextlib.contextmanager
    def _transaction(self) -> Generator[Any]:
        """Context manager for ACID transactions."""
        provider, conn = self._open_connection()
        conn.execute("BEGIN IMMEDIATE")
        try:
            yield conn
            conn.commit()
        except Exception:  # noqa: BLE001
            conn.rollback()
            raise
        finally:
            provider.disconnect()

    # === Canonical Entity Operations ===

    def add_entity(self, entity: Entity) -> bool:
        """
        Add or update a canonical entity.

        Args:
            entity: Entity to add

        Returns:
            True if successful
        """
        with self._transaction() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO entities
                (entity_id, name, properties, source_files, merged_from, is_canonical, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
                (
                    entity.entity_id,
                    entity.name,
                    json.dumps(entity.properties),
                    json.dumps(entity.source_files),
                    json.dumps(entity.merged_from),
                    1 if entity.is_canonical else 0,
                    entity.created_at,
                ),
            )
        return True

    def get_entity(self, entity_id: str) -> Entity | None:
        """
        Get a canonical entity by ID.

        Args:
            entity_id: Entity identifier

        Returns:
            Entity or None
        """
        with self._get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM entities WHERE entity_id = ?", (entity_id,)
            ).fetchone()

            if row:
                return Entity(
                    entity_id=row["entity_id"],
                    name=row["name"],
                    properties=json.loads(row["properties"]),
                    source_files=json.loads(row["source_files"]),
                    merged_from=json.loads(row["merged_from"]),
                    is_canonical=bool(row["is_canonical"]),
                    created_at=row["created_at"],
                )
            return None

    def find_entity_by_name(self, name: str) -> Entity | None:
        """
        Find a canonical entity by name.

        Args:
            name: Entity name

        Returns:
            Entity or None
        """
        with self._get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM entities WHERE name = ? AND is_canonical = 1", (name,)
            ).fetchone()

            if row:
                return Entity(
                    entity_id=row["entity_id"],
                    name=row["name"],
                    properties=json.loads(row["properties"]),
                    source_files=json.loads(row["source_files"]),
                    merged_from=json.loads(row["merged_from"]),
                    is_canonical=bool(row["is_canonical"]),
                    created_at=row["created_at"],
                )
            return None

    def search_entities(
        self, name_pattern: str | None = None, property_filter: dict | None = None, limit: int = 100
    ) -> list[Entity]:
        """
        Search for canonical entities.

        Args:
            name_pattern: Optional SQL LIKE pattern for name
            property_filter: Optional dict of property key-value pairs
            limit: Maximum results

        Returns:
            List of matching Entities
        """
        with self._get_connection() as conn:
            query = "SELECT * FROM entities WHERE is_canonical = 1"
            params = []

            if name_pattern:
                query += " AND name LIKE ?"
                params.append(name_pattern)

            if property_filter:
                for key, value in property_filter.items():
                    query += f" AND json_extract(properties, '$.{key}') = ?"
                    params.append(value)

            query += " LIMIT ?"
            params.append(limit)

            rows = conn.execute(query, params).fetchall()

            return [
                Entity(
                    entity_id=row["entity_id"],
                    name=row["name"],
                    properties=json.loads(row["properties"]),
                    source_files=json.loads(row["source_files"]),
                    merged_from=json.loads(row["merged_from"]),
                    is_canonical=bool(row["is_canonical"]),
                    created_at=row["created_at"],
                )
                for row in rows
            ]

    # === Canonical Relation Operations ===

    def add_relation(self, relation: Relation) -> bool:
        """
        Add or update a canonical relation.

        Args:
            relation: Relation to add

        Returns:
            True if successful

        Raises:
            ValueError: If source or target entity doesn't exist
        """
        # Validate entities exist
        if not self.get_entity(relation.source_id):
            raise ValueError(f"Source entity not found: {relation.source_id}")
        if not self.get_entity(relation.target_id):
            raise ValueError(f"Target entity not found: {relation.target_id}")

        with self._transaction() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO relations
                (relation_id, source_id, target_id, relation_type, properties, source_files, confidence, is_canonical, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
                (
                    relation.relation_id,
                    relation.source_id,
                    relation.target_id,
                    relation.relation_type,
                    json.dumps(relation.properties),
                    json.dumps(relation.source_files),
                    relation.confidence,
                    1 if relation.is_canonical else 0,
                    relation.created_at,
                ),
            )
        return True

    def get_relation(self, relation_id: str) -> Relation | None:
        """Get a canonical relation by ID."""
        with self._get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM relations WHERE relation_id = ?", (relation_id,)
            ).fetchone()

            if row:
                return Relation(
                    relation_id=row["relation_id"],
                    source_id=row["source_id"],
                    target_id=row["target_id"],
                    relation_type=row["relation_type"],
                    properties=json.loads(row["properties"]),
                    source_files=json.loads(row["source_files"]),
                    confidence=row["confidence"],
                    is_canonical=bool(row["is_canonical"]),
                    created_at=row["created_at"],
                )
            return None

    def get_relations_for_entity(self, entity_id: str, direction: str = "both") -> list[Relation]:
        """
        Get all relations for an entity.

        Args:
            entity_id: Entity identifier
            direction: 'outgoing', 'incoming', or 'both'

        Returns:
            List of Relations
        """
        with self._get_connection() as conn:
            if direction == "outgoing":
                rows = conn.execute(
                    "SELECT * FROM relations WHERE source_id = ? AND is_canonical = 1", (entity_id,)
                ).fetchall()
            elif direction == "incoming":
                rows = conn.execute(
                    "SELECT * FROM relations WHERE target_id = ? AND is_canonical = 1", (entity_id,)
                ).fetchall()
            else:  # both
                rows = conn.execute(
                    """
                    SELECT * FROM relations
                    WHERE (source_id = ? OR target_id = ?)
                    AND is_canonical = 1
                """,
                    (entity_id, entity_id),
                ).fetchall()

            return [
                Relation(
                    relation_id=row["relation_id"],
                    source_id=row["source_id"],
                    target_id=row["target_id"],
                    relation_type=row["relation_type"],
                    properties=json.loads(row["properties"]),
                    source_files=json.loads(row["source_files"]),
                    confidence=row["confidence"],
                    is_canonical=bool(row["is_canonical"]),
                    created_at=row["created_at"],
                )
                for row in rows
            ]

    # === Candidate Operations (for Fusion) ===

    def add_candidate_entity(self, candidate: CandidateEntity) -> bool:
        """Add a candidate entity for fusion."""
        with self._transaction() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO candidate_entities
                (candidate_id, name, properties, source_file, embedding, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
            """,
                (
                    candidate.entity_id,
                    candidate.name,
                    json.dumps(candidate.properties),
                    candidate.source_file,
                    json.dumps(candidate.embedding) if candidate.embedding else None,
                    time.time(),
                ),
            )
        return True

    def add_candidate_relation(self, candidate: CandidateRelation) -> bool:
        """Add a candidate relation for fusion."""
        with self._transaction() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO candidate_relations
                (candidate_id, source_id, target_id, relation_type, properties, confidence, source_file, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
                (
                    f"{candidate.source_id}_{candidate.target_id}_{candidate.relation_type}",
                    candidate.source_id,
                    candidate.target_id,
                    candidate.relation_type,
                    json.dumps(candidate.properties),
                    candidate.confidence,
                    candidate.source_file,
                    time.time(),
                ),
            )
        return True

    def get_candidate_entities(self, source_file: str | None = None) -> list[CandidateEntity]:
        """Get candidate entities, optionally filtered by source file."""
        with self._get_connection() as conn:
            if source_file:
                rows = conn.execute(
                    "SELECT * FROM candidate_entities WHERE source_file = ?", (source_file,)
                ).fetchall()
            else:
                rows = conn.execute("SELECT * FROM candidate_entities").fetchall()

            return [
                CandidateEntity(
                    entity_id=row["candidate_id"],
                    name=row["name"],
                    properties=json.loads(row["properties"]),
                    source_file=row["source_file"],
                    embedding=json.loads(row["embedding"]) if row["embedding"] else None,
                )
                for row in rows
            ]

    def get_candidate_relations(self, source_file: str | None = None) -> list[CandidateRelation]:
        """Get candidate relations, optionally filtered by source file."""
        with self._get_connection() as conn:
            if source_file:
                rows = conn.execute(
                    "SELECT * FROM candidate_relations WHERE source_file = ?", (source_file,)
                ).fetchall()
            else:
                rows = conn.execute("SELECT * FROM candidate_relations").fetchall()

            return [
                CandidateRelation(
                    source_id=row["source_id"],
                    target_id=row["target_id"],
                    relation_type=row["relation_type"],
                    properties=json.loads(row["properties"]),
                    confidence=row["confidence"],
                    source_file=row["source_file"],
                )
                for row in rows
            ]

    # === Utility Methods ===

    def clear_candidates(self, source_file: str | None = None) -> bool:
        """Clear candidate entities and relations."""
        with self._transaction() as conn:
            if source_file:
                conn.execute("DELETE FROM candidate_entities WHERE source_file = ?", (source_file,))
                conn.execute(
                    "DELETE FROM candidate_relations WHERE source_file = ?", (source_file,)
                )
            else:
                conn.execute("DELETE FROM candidate_entities")
                conn.execute("DELETE FROM candidate_relations")
        return True

    def get_graph_stats(self) -> dict:
        """Get statistics about the knowledge graph."""
        with self._get_connection() as conn:
            entity_count = conn.execute(
                "SELECT COUNT(*) FROM entities WHERE is_canonical = 1"
            ).fetchone()[0]

            relation_count = conn.execute(
                "SELECT COUNT(*) FROM relations WHERE is_canonical = 1"
            ).fetchone()[0]

            candidate_entity_count = conn.execute(
                "SELECT COUNT(*) FROM candidate_entities"
            ).fetchone()[0]

            candidate_relation_count = conn.execute(
                "SELECT COUNT(*) FROM candidate_relations"
            ).fetchone()[0]

            return {
                "canonical_entities": entity_count,
                "canonical_relations": relation_count,
                "candidate_entities": candidate_entity_count,
                "candidate_relations": candidate_relation_count,
            }

    def ping(self) -> bool:
        """Health check for GraphStore."""
        try:
            self.get_graph_stats()
            return True
        except (TypeError, ValueError, AttributeError, RuntimeError):
            return False
