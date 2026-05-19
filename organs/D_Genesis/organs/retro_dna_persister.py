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
# Retro Dna Persister ≡ Module
# 内涵 ≝ {Retro, Dna, Persister}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, RetroDnaPersister)}
# 功能 ⊢ {Retro_Dna, Dna_Persister, Persister_Init}
# =============================================================================

# ---
# domain: D-Genesis
# layer: organ
# status: active
# ---

import json
import sqlite3
import threading
from dataclasses import dataclass, field


@dataclass
class ArchetypeRecord:
    """Immutable record for a retrotranscribed archetype."""

    archetype_id: str
    name: str
    version: str
    pattern_data: dict
    source_experience: str
    fitness_score: float
    created_at: float
    lineage: list[str] = field(default_factory=list)


_CREATE_TABLE_SQL = """\
CREATE TABLE IF NOT EXISTS dna_archetypes (
    id          TEXT PRIMARY KEY,
    name        TEXT NOT NULL,
    version     TEXT NOT NULL,
    pattern_data TEXT NOT NULL,
    source      TEXT NOT NULL,
    fitness     REAL NOT NULL,
    created_at  REAL NOT NULL,
    lineage     TEXT NOT NULL,
    promoted    INTEGER NOT NULL DEFAULT 0
)
"""


class RetroDNAPersister:
    """Bridge wiring RetrotranscriptionPipeline output to Z-Spore archetype storage."""

    def __init__(self, db_path: str | None = None) -> None:
        self._db_path = db_path or ":memory:"
        self._lock = threading.Lock()
        self._conn = sqlite3.connect(self._db_path, check_same_thread=False)
        self._conn.execute("PRAGMA journal_mode=WAL")
        self._conn.execute(_CREATE_TABLE_SQL)
        self._conn.commit()

    # ── persistence ──────────────────────────────────────────────────

    def persist_archetype(self, record: ArchetypeRecord) -> bool:
        with self._lock:
            try:
                self._conn.execute(
                    "INSERT INTO dna_archetypes "
                    "(id, name, version, pattern_data, source, fitness, created_at, lineage) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                    (
                        record.archetype_id,
                        record.name,
                        record.version,
                        json.dumps(record.pattern_data),
                        record.source_experience,
                        record.fitness_score,
                        record.created_at,
                        json.dumps(record.lineage),
                    ),
                )
                self._conn.commit()
                return True
            except sqlite3.IntegrityError:
                return False

    def get_archetype(self, archetype_id: str) -> ArchetypeRecord | None:
        with self._lock:
            row = self._conn.execute(
                "SELECT id, name, version, pattern_data, source, fitness, created_at, lineage "
                "FROM dna_archetypes WHERE id = ?",
                (archetype_id,),
            ).fetchone()
        if row is None:
            return None
        return self._row_to_record(row)

    def list_archetypes(self, min_fitness: float = 0.0) -> list[ArchetypeRecord]:
        with self._lock:
            rows = self._conn.execute(
                "SELECT id, name, version, pattern_data, source, fitness, created_at, lineage "
                "FROM dna_archetypes WHERE fitness >= ? ORDER BY fitness DESC",
                (min_fitness,),
            ).fetchall()
        return [self._row_to_record(r) for r in rows]

    def get_lineage_tree(self, archetype_id: str) -> list[ArchetypeRecord]:
        """Recursively trace parent archetypes via lineage field."""
        visited: set[str] = set()
        result: list[ArchetypeRecord] = []
        queue = [archetype_id]
        while queue:
            aid = queue.pop(0)
            if aid in visited:
                continue
            visited.add(aid)
            record = self.get_archetype(aid)
            if record is None:
                continue
            result.append(record)
            queue.extend(record.lineage)
        return result

    def promote_to_genome(self, archetype_id: str) -> dict:
        with self._lock:
            row = self._conn.execute(
                "SELECT id, name, version, pattern_data, source, fitness, created_at, lineage "
                "FROM dna_archetypes WHERE id = ?",
                (archetype_id,),
            ).fetchone()
            if row is None:
                return {}
            self._conn.execute(
                "UPDATE dna_archetypes SET promoted = 1 WHERE id = ?",
                (archetype_id,),
            )
            self._conn.commit()
        rec = self._row_to_record(row)
        return {
            "genome_id": rec.archetype_id,
            "name": rec.name,
            "version": rec.version,
            "pattern_data": rec.pattern_data,
            "fitness": rec.fitness_score,
            "promoted": True,
        }

    def get_fitness_ranking(self, top_k: int = 10) -> list[ArchetypeRecord]:
        with self._lock:
            rows = self._conn.execute(
                "SELECT id, name, version, pattern_data, source, fitness, created_at, lineage "
                "FROM dna_archetypes ORDER BY fitness DESC LIMIT ?",
                (top_k,),
            ).fetchall()
        return [self._row_to_record(r) for r in rows]

    def update_fitness(self, archetype_id: str, new_fitness: float) -> bool:
        with self._lock:
            cur = self._conn.execute(
                "UPDATE dna_archetypes SET fitness = ? WHERE id = ?",
                (new_fitness, archetype_id),
            )
            self._conn.commit()
            return cur.rowcount > 0

    def count(self) -> int:
        with self._lock:
            row = self._conn.execute("SELECT COUNT(*) FROM dna_archetypes").fetchone()
            return row[0] if row else 0

    def prune_low_fitness(self, threshold: float) -> int:
        with self._lock:
            cur = self._conn.execute("DELETE FROM dna_archetypes WHERE fitness < ?", (threshold,))
            self._conn.commit()
            return cur.rowcount

    # ── helpers ──────────────────────────────────────────────────────

    @staticmethod
    def _row_to_record(row: tuple) -> ArchetypeRecord:
        return ArchetypeRecord(
            archetype_id=row[0],
            name=row[1],
            version=row[2],
            pattern_data=json.loads(row[3]),
            source_experience=row[4],
            fitness_score=row[5],
            created_at=row[6],
            lineage=json.loads(row[7]),
        )
