"""
---
Type: Organ
Status: Active
Layer: D-Excretion
Owner: '@Prime'
Constraint: '[!!] KNOWLEDGE_EXTRACTION'
Summary: KnowledgeDistiller — extracts and stores recurring patterns from archived data
Tags:
- distill
- knowledge
- excretion
Authority: organs/D-Excretion/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Knowledge Distiller ≡ Module
# 内涵 ≝ {Knowledge, Distiller}
# 外延 ≝ {e | e ∈ D-Excretion ∧ implements(e, KnowledgeDistiller)}
# 功能 ⊢ {Knowledge_Distiller, Init_Knowledge, Validate_Distiller}
# =============================================================================

import hashlib
import json
import logging
import sqlite3
import time
from collections import Counter
from pathlib import Path
from typing import Any

import sys
import uuid

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ModuleNotFoundError, ImportError):
    class BaseMembrane:  # type: ignore[no-redef]
        """Minimal stub used when the nucleus is not present."""
        def __init__(self, metadata_path: str = "unknown"):
            self.metadata_path = metadata_path
            self.organ_name = metadata_path.split("/")[-1].replace(".py", "")

        def __init__(self, metadata_path: str = "unknown"):
            self.metadata_path = metadata_path
            self.organ_name = metadata_path.split("/")[-1].replace(".py", "")
            self.organ_id = str(uuid.uuid4())
            self.status = "INITIALIZING"
            self.energy_consumed = 0.0
            self._security_gateway = None

        def initialize(self) -> None:
            self.status = "ACTIVE"

        def shutdown(self) -> None:
            self.status = "SHUTDOWN"

        def call(self, action: str, params=None):
            return {"status": "ok", "action": action}



_log = logging.getLogger(__name__)

DEFAULT_DB_PATH = Path.home() / ".bos" / "data" / "knowledge_patterns.db"


class KnowledgeDistiller(BaseMembrane):
    """Extract recurring patterns from records and store them durably in SQLite.

    Provides frequency-analysis distillation, pattern persistence, recall by
    key prefix, and TTL-based pruning.
    """

    MAX_EXAMPLES: int = 5

    def __init__(self, db_path: Path | None = None) -> None:
        super().__init__(metadata_path="organs/D-Excretion/organs/knowledge_distiller.py")
        self.db_path = Path(db_path) if db_path else DEFAULT_DB_PATH
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS patterns (
                    id         TEXT PRIMARY KEY,
                    pattern_key TEXT NOT NULL,
                    data        TEXT NOT NULL DEFAULT '{}',
                    metadata    TEXT NOT NULL DEFAULT '{}',
                    created_at  REAL NOT NULL,
                    updated_at  REAL NOT NULL
                )
                """
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_pattern_key ON patterns(pattern_key)"
            )
            conn.commit()

    @staticmethod
    def _extract_tokens(record: Any) -> list[str]:
        """Recursively pull flat string tokens from *record*."""
        tokens: list[str] = []
        if isinstance(record, str):
            tokens.append(record)
        elif isinstance(record, dict):
            for k, v in record.items():
                tokens.append(str(k))
                tokens.extend(KnowledgeDistiller._extract_tokens(v))
        elif isinstance(record, (list, tuple)):
            for item in record:
                tokens.extend(KnowledgeDistiller._extract_tokens(item))
        return tokens

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def distill(self, records: list[dict]) -> dict:
        """Analyse *records* via frequency analysis.

        Returns::

            {
                "top_patterns": [{"token": str, "count": int}, ...],
                "frequency_map": {token: count, ...},
                "confidence": float,   # 0.0–1.0, fraction of tokens seen >1 time
            }
        """
        if not records:
            return {"top_patterns": [], "frequency_map": {}, "confidence": 0.0}

        all_tokens: list[str] = []
        for rec in records:
            all_tokens.extend(self._extract_tokens(rec))

        counter = Counter(all_tokens)
        freq_map: dict[str, int] = dict(counter)

        # confidence = fraction of unique tokens that appear more than once
        recurring = sum(1 for v in freq_map.values() if v > 1)
        total_unique = len(freq_map) or 1
        confidence = round(recurring / total_unique, 4)

        top = [
            {"token": tok, "count": cnt}
            for tok, cnt in counter.most_common(20)
        ]

        return {
            "top_patterns": top,
            "frequency_map": freq_map,
            "confidence": confidence,
        }

    def store_pattern(
        self,
        pattern_key: str,
        data: dict,
        metadata: dict | None = None,
    ) -> str:
        """Persist a pattern under *pattern_key*.

        Returns the generated record ``id`` (sha256-based).
        """
        now = time.time()
        metadata = metadata or {}
        raw = f"{pattern_key}:{json.dumps(data, sort_keys=True)}:{now}"
        record_id = hashlib.sha256(raw.encode()).hexdigest()[:16]

        with self._connect() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO patterns
                    (id, pattern_key, data, metadata, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    record_id,
                    pattern_key,
                    json.dumps(data),
                    json.dumps(metadata),
                    now,
                    now,
                ),
            )
            conn.commit()
        _log.debug("Stored pattern key=%r id=%s", pattern_key, record_id)
        return record_id

    def recall_patterns(self, pattern_key: str, limit: int = 10) -> list[dict]:
        """Return stored patterns whose key starts with *pattern_key*.

        Each item::

            {"id": str, "pattern_key": str, "data": dict,
             "metadata": dict, "created_at": float, "updated_at": float}
        """
        like = f"{pattern_key}%"
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT id, pattern_key, data, metadata, created_at, updated_at
                FROM patterns
                WHERE pattern_key LIKE ?
                ORDER BY updated_at DESC
                LIMIT ?
                """,
                (like, limit),
            ).fetchall()
        return [
            {
                "id": r["id"],
                "pattern_key": r["pattern_key"],
                "data": json.loads(r["data"]),
                "metadata": json.loads(r["metadata"]),
                "created_at": r["created_at"],
                "updated_at": r["updated_at"],
            }
            for r in rows
        ]

    def prune_old_patterns(self, max_age_days: int = 30) -> int:
        """Delete patterns older than *max_age_days* days.

        Returns the number of deleted records.
        """
        cutoff = time.time() - (max_age_days * 86_400)
        with self._connect() as conn:
            cursor = conn.execute(
                "DELETE FROM patterns WHERE created_at < ?", (cutoff,)
            )
            conn.commit()
            deleted = cursor.rowcount
        _log.info("Pruned %d patterns older than %d days", deleted, max_age_days)
        return deleted
