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
# Harvest Integration Bridge ≡ Module
# 内涵 ≝ {Harvest, Integration, Bridge}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, HarvestIntegrationBridge)}
# 功能 ⊢ {Harvest_Integration, Integration_Bridge, Bridge_Init}
# =============================================================================

# ---
# domain: D-KnowledgeIntegration
# layer: organ
# status: active
# ---

"""
Harvest Integration Bridge — connects D-Harvest KnowledgeStore to
D-Memory FactGraph via validation and triple extraction.

Pipeline: KnowledgeStore → validate → transform → FactGraph
"""

import json
import logging
import re
import sqlite3
import threading
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path

_log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Data models
# ---------------------------------------------------------------------------

# FIX: 统一质量门槛为 0.6，与其他Importer保持一致
QUALITY_THRESHOLD = 0.6


@dataclass
class HarvestItem:
    """Single knowledge item from the harvest store."""

    id: int
    title: str
    content: str
    source_url: str
    quality_score: float
    content_hash: str
    created_at: str
    synced: bool


@dataclass
class FactTriple:
    """RDF-style (subject, predicate, object) with provenance metadata."""

    subject: str
    predicate: str
    object: str
    metadata: dict[str, str] = field(default_factory=dict)


@dataclass
class ValidationResult:
    """Outcome of validating a single harvest item."""

    valid: bool
    reason: str


@dataclass
class SyncResult:
    """Summary of a sync_harvest_to_facts run."""

    synced_count: int = 0
    skipped_count: int = 0
    failed_count: int = 0
    errors: list[str] = field(default_factory=list)


@dataclass
class SyncStatus:
    """Current state of the harvest→fact-graph pipeline."""

    total: int = 0
    synced: int = 0
    pending: int = 0
    failed: int = 0


# ---------------------------------------------------------------------------
# Schemas
# ---------------------------------------------------------------------------

_HARVEST_SCHEMA = """\
CREATE TABLE IF NOT EXISTS knowledge_items (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    title       TEXT    NOT NULL,
    content     TEXT    NOT NULL,
    source_url  TEXT    NOT NULL DEFAULT '',
    quality_score REAL  NOT NULL DEFAULT 0.0,
    content_hash  TEXT  NOT NULL DEFAULT '',
    created_at  TEXT    NOT NULL DEFAULT (datetime('now')),
    synced_to_graph INTEGER NOT NULL DEFAULT 0
)
"""

_FACT_GRAPH_SCHEMA = """\
CREATE TABLE IF NOT EXISTS fact_triples (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    sub         TEXT    NOT NULL,
    pred        TEXT    NOT NULL,
    obj         TEXT    NOT NULL,
    metadata    TEXT    NOT NULL DEFAULT '{}',
    timestamp   TEXT    NOT NULL DEFAULT (datetime('now')),
    importance  REAL    NOT NULL DEFAULT 0.5
)
"""

# ---------------------------------------------------------------------------
# Bridge
# ---------------------------------------------------------------------------


class HarvestIntegrationBridge:
    """Synchronises harvested knowledge into the fact graph.

    DEPRECATED: This class uses a separate SQLite database for sync status.
    Use FactGraphImporter with KnowledgeStore instead for unified sync.

    Reads unsynced rows from the harvest SQLite store, validates each
    item, extracts (subject, predicate, object) triples, and writes
    them into the fact-graph SQLite database.  Successfully synced
    items are marked so they are not processed again.

    Note: This class maintains its own sync state (synced_to_graph column)
    which is separate from KnowledgeStore.factgraph_synced. This dual-write
    architecture is deprecated in favor of using KnowledgeStore as the
    single source of truth.
    """

    def __init__(
        self,
        harvest_db_path: Path,
        fact_graph_db_path: Path,
        quality_threshold: float = QUALITY_THRESHOLD,
    ) -> None:
        self._harvest_path = harvest_db_path
        self._fact_graph_path = fact_graph_db_path
        self._quality_threshold = quality_threshold
        self._lock = threading.Lock()

        self._harvest_conn = self._open(harvest_db_path)
        self._fact_graph_conn = self._open(fact_graph_db_path)

        self._ensure_harvest_schema()
        self._ensure_fact_graph_schema()

    # -- public API ---------------------------------------------------------

    def sync_harvest_to_facts(self, batch_size: int = 100) -> SyncResult:
        """Read unsynced items, validate, transform, and write triples."""
        result = SyncResult()

        with self._lock:
            items = self._fetch_unsynced(batch_size)
            for item in items:
                vr = self.validate_item(item)
                if not vr.valid:
                    result.skipped_count += 1
                    continue
                try:
                    triples = self.transform_to_triples(item)
                    self._write_triples(triples, item.quality_score)
                    self._mark_synced(item.id)
                    result.synced_count += 1
                except Exception as exc:  # noqa: BLE001
                    result.failed_count += 1
                    result.errors.append(f"item {item.id}: {exc}")
                    _log.warning("Failed to sync item %s: %s", item.id, exc)

        return result

    def validate_item(self, item: HarvestItem) -> ValidationResult:
        """Check quality, non-empty content, and valid structure."""
        if not item.content or not item.content.strip():
            return ValidationResult(valid=False, reason="empty content")
        if not item.title or not item.title.strip():
            return ValidationResult(valid=False, reason="empty title")
        if item.quality_score < self._quality_threshold:
            return ValidationResult(
                valid=False,
                reason=f"quality {item.quality_score} below threshold {self._quality_threshold}",
            )
        return ValidationResult(valid=True, reason="ok")

    def transform_to_triples(self, item: HarvestItem) -> list[FactTriple]:
        """Convert a harvest item into (subject, predicate, object) triples."""
        provenance = {
            "harvest_id": str(item.id),
            "content_hash": item.content_hash,
            "created_at": item.created_at,
        }

        triples: list[FactTriple] = []

        topic = self._extract_topic(item.title)
        triples.append(
            FactTriple(
                subject=item.title,
                predicate="is_about",
                object=topic,
                metadata={**provenance, "source_url": item.source_url},
            )
        )

        summary = self._summarise_content(item.content)
        triples.append(
            FactTriple(
                subject=item.title,
                predicate="contains_knowledge",
                object=summary,
                metadata=provenance,
            )
        )

        if item.source_url:
            triples.append(
                FactTriple(
                    subject=item.title,
                    predicate="sourced_from",
                    object=item.source_url,
                    metadata=provenance,
                )
            )

        triples.append(
            FactTriple(
                subject=item.title,
                predicate="has_quality",
                object=str(item.quality_score),
                metadata=provenance,
            )
        )

        return triples

    def get_sync_status(self) -> SyncStatus:
        """Report counts of total / synced / pending / failed items."""
        cur = self._harvest_conn.cursor()
        cur.execute("SELECT COUNT(*) FROM knowledge_items")
        total = cur.fetchone()[0]
        cur.execute("SELECT COUNT(*) FROM knowledge_items WHERE synced_to_graph = 1")
        synced = cur.fetchone()[0]
        pending = total - synced
        return SyncStatus(total=total, synced=synced, pending=pending, failed=0)

    def close(self) -> None:
        """Close both database connections."""
        self._harvest_conn.close()
        self._fact_graph_conn.close()

    # -- internal helpers ---------------------------------------------------

    @staticmethod
    def _open(path: Path) -> sqlite3.Connection:
        path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(path), check_same_thread=False)
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA busy_timeout=5000")
        conn.row_factory = sqlite3.Row
        return conn

    def _ensure_harvest_schema(self) -> None:
        self._harvest_conn.execute(_HARVEST_SCHEMA)
        self._harvest_conn.commit()

    def _ensure_fact_graph_schema(self) -> None:
        self._fact_graph_conn.execute(_FACT_GRAPH_SCHEMA)
        self._fact_graph_conn.commit()

    def _fetch_unsynced(self, limit: int) -> list[HarvestItem]:
        cur = self._harvest_conn.cursor()
        cur.execute(
            "SELECT id, title, content, source_url, quality_score, "
            "content_hash, created_at, synced_to_graph "
            "FROM knowledge_items WHERE synced_to_graph = 0 "
            "ORDER BY id LIMIT ?",
            (limit,),
        )
        return [
            HarvestItem(
                id=row["id"],
                title=row["title"],
                content=row["content"],
                source_url=row["source_url"],
                quality_score=row["quality_score"],
                content_hash=row["content_hash"],
                created_at=row["created_at"],
                synced=bool(row["synced_to_graph"]),
            )
            for row in cur.fetchall()
        ]

    def _write_triples(self, triples: list[FactTriple], importance: float) -> None:
        cur = self._fact_graph_conn.cursor()
        now = datetime.now(UTC).isoformat()
        # FIX: 批量插入后一次性提交，避免每条记录都提交导致的性能问题
        for t in triples:
            cur.execute(
                "INSERT INTO fact_triples (sub, pred, obj, metadata, timestamp, importance) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (
                    t.subject,
                    t.predicate,
                    t.object,
                    json.dumps(t.metadata),
                    now,
                    importance,
                ),
            )
        # 循环结束后一次性提交
        self._fact_graph_conn.commit()

    def _mark_synced(self, item_id: int) -> None:
        self._harvest_conn.execute(
            "UPDATE knowledge_items SET synced_to_graph = 1 WHERE id = ?",
            (item_id,),
        )
        self._harvest_conn.commit()

    # -- extraction heuristics ----------------------------------------------

    _STOP_WORDS = frozenset(
        {
            "a",
            "an",
            "the",
            "of",
            "in",
            "to",
            "for",
            "and",
            "or",
            "on",
            "with",
            "by",
            "is",
            "are",
            "was",
            "were",
            "be",
            "been",
            "being",
            "at",
            "from",
            "as",
            "into",
            "about",
            "how",
            "what",
            "which",
        }
    )

    @classmethod
    def _extract_topic(cls, title: str) -> str:
        """Derive a topic keyword from the title."""
        words = re.findall(r"[A-Za-z0-9]+", title.lower())
        meaningful = [w for w in words if w not in cls._STOP_WORDS]
        return meaningful[0] if meaningful else title.lower().strip()

    @staticmethod
    def _summarise_content(content: str, max_len: int = 200) -> str:
        """Return first *max_len* characters of content as a summary."""
        text = content.strip()
        if len(text) <= max_len:
            return text
        return text[:max_len] + "…"
