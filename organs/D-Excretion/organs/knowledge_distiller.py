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
---
"""
import json
import logging
import sqlite3
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

_log = logging.getLogger(__name__)

DEFAULT_DB_PATH = Path.home() / ".bos" / "data" / "patterns.db"


@dataclass
class Pattern:
    """Represents a distilled pattern extracted from archived records."""

    key: str
    frequency: int
    examples: list[Any] = field(default_factory=list)
    first_seen: float = field(default_factory=time.time)
    last_seen: float = field(default_factory=time.time)

    def to_dict(self) -> dict:
        return {
            "key": self.key,
            "frequency": self.frequency,
            "examples": self.examples,
            "first_seen": self.first_seen,
            "last_seen": self.last_seen,
        }

    @classmethod
    def from_dict(cls, d: dict) -> "Pattern":
        return cls(
            key=d["key"],
            frequency=d["frequency"],
            examples=d.get("examples", []),
            first_seen=d.get("first_seen", 0.0),
            last_seen=d.get("last_seen", 0.0),
        )


class KnowledgeDistiller:
    """Extract recurring patterns from a list of records and store them durably.

    The distiller scans records for repeated string tokens (or any hashable
    ``str`` values within the record payload), tracks their frequency, and
    keeps up to ``max_examples`` representative samples per pattern.
    """

    MAX_EXAMPLES: int = 5

    def __init__(self, db_path: Path | None = None) -> None:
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
                    key        TEXT PRIMARY KEY,
                    frequency  INTEGER NOT NULL DEFAULT 1,
                    examples   TEXT NOT NULL DEFAULT '[]',
                    first_seen REAL  NOT NULL,
                    last_seen  REAL  NOT NULL
                )
                """
            )
            conn.commit()

    @staticmethod
    def _extract_tokens(record: Any) -> list[str]:
        """Pull flat string tokens from *record* for frequency counting."""
        tokens: list[str] = []
        if isinstance(record, str):
            tokens.append(record)
        elif isinstance(record, dict):
            for v in record.values():
                tokens.extend(KnowledgeDistiller._extract_tokens(v))
        elif isinstance(record, (list, tuple)):
            for item in record:
                tokens.extend(KnowledgeDistiller._extract_tokens(item))
        return tokens

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def distill(self, records: list[Any]) -> list[Pattern]:
        """Analyse *records* and return the list of discovered :class:`Pattern` s.

        Patterns are ranked by frequency (descending).
        """
        freq: dict[str, int] = {}
        examples: dict[str, list[Any]] = {}

        for rec in records:
            tokens = self._extract_tokens(rec)
            seen = set(tokens)
            for token in seen:
                freq[token] = freq.get(token, 0) + 1
                ex_list = examples.setdefault(token, [])
                if len(ex_list) < self.MAX_EXAMPLES and rec not in ex_list:
                    ex_list.append(rec)

        now = time.time()
        return sorted(
            [
                Pattern(
                    key=k,
                    frequency=v,
                    examples=examples.get(k, []),
                    first_seen=now,
                    last_seen=now,
                )
                for k, v in freq.items()
                if v > 1  # only recurring patterns
            ],
            key=lambda p: p.frequency,
            reverse=True,
        )

    def store_pattern(self, pattern: Pattern) -> None:
        """Upsert *pattern* into the durable pattern store."""
        now = time.time()
        with self._connect() as conn:
            existing = conn.execute(
                "SELECT frequency, examples, first_seen FROM patterns WHERE key = ?",
                (pattern.key,),
            ).fetchone()

            if existing:
                new_freq = existing["frequency"] + pattern.frequency
                ex = json.loads(existing["examples"])
                for sample in pattern.examples:
                    if sample not in ex and len(ex) < self.MAX_EXAMPLES:
                        ex.append(sample)
                conn.execute(
                    """
                    UPDATE patterns
                    SET frequency = ?, examples = ?, last_seen = ?
                    WHERE key = ?
                    """,
                    (new_freq, json.dumps(ex), now, pattern.key),
                )
            else:
                conn.execute(
                    """
                    INSERT INTO patterns (key, frequency, examples, first_seen, last_seen)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        pattern.key,
                        pattern.frequency,
                        json.dumps(pattern.examples[: self.MAX_EXAMPLES]),
                        pattern.first_seen,
                        now,
                    ),
                )
            conn.commit()
        _log.debug("Stored pattern key=%r freq=%d", pattern.key, pattern.frequency)

    def recall_patterns(self, query: str) -> list[Pattern]:
        """Return stored patterns whose key contains *query* (case-insensitive)."""
        like = f"%{query.lower()}%"
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT key, frequency, examples, first_seen, last_seen
                FROM patterns
                WHERE LOWER(key) LIKE ?
                ORDER BY frequency DESC
                """,
                (like,),
            ).fetchall()
        return [
            Pattern(
                key=r["key"],
                frequency=r["frequency"],
                examples=json.loads(r["examples"]),
                first_seen=r["first_seen"],
                last_seen=r["last_seen"],
            )
            for r in rows
        ]
