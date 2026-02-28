#!/usr/bin/env python3
"""
RFC Events — RFC lifecycle event emitter for SharedBrain.

Writes RFC lifecycle transitions to the existing HIVE_CORE.db events table,
AND appends a one-line entry to the Hive Bulletin (Gap-8 fix), enabling
Hive Bulletin and other subscribers to observe RFC state changes.

Event types:
    rfc.created      — new RFC file detected by MetaReasoningEngine / evo_loop
    rfc.promoted     — status moved to REVIEW or ACTIVE
    rfc.started      — status moved to EXECUTING
    rfc.completed    — status moved to DONE
    rfc.cancelled    — status moved to CANCELLED
"""

from __future__ import annotations

import json
import sqlite3
import time
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HIVE_DB = ROOT / "HIVE_CORE.db"
BULLETIN_PATH = ROOT / "08-infrastructure/01-hive/bulletin.md"

# Canonical event type prefix
_PREFIX = "rfc"

# Human-readable labels for bulletin entries
_BULLETIN_LABELS: dict[str, str] = {
    "created": "📄 RFC Created",
    "promoted": "🔼 RFC Promoted",
    "started": "▶️  RFC Started",
    "completed": "✅ RFC Completed",
    "cancelled": "❌ RFC Cancelled",
    "council_debate_started": "🏛️  Council Debate Started",
    "gene_distilled": "🧬 Gene Distilled",
}


def emit(
    event_type: str,
    rfc_id: str,
    payload: dict | None = None,
    db_path: Path = HIVE_DB,
) -> str:
    """Emit an RFC lifecycle event to HIVE_CORE.db events table.

    Args:
        event_type: short suffix, e.g. "created", "completed"
        rfc_id:     RFC identifier string, e.g. "RFC-019"
        payload:    extra metadata dict (serialised to JSON in payload column)
        db_path:    path to HIVE_CORE.db (defaults to repo root)

    Returns:
        event_id (UUID string)
    """
    event_id = str(uuid.uuid4())
    full_type = f"{_PREFIX}.{event_type}"
    data = payload or {}
    data.setdefault("rfc_id", rfc_id)

    if db_path.exists():
        try:
            with sqlite3.connect(db_path) as conn:
                # Ensure events table exists (may not have been created yet)
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS events (
                        id TEXT PRIMARY KEY,
                        timestamp REAL,
                        type TEXT,
                        payload TEXT,
                        status TEXT,
                        git_status TEXT,
                        vector_status TEXT,
                        git_commit_hash TEXT,
                        vector_embedding_hash TEXT,
                        intent_id TEXT,
                        causality_id TEXT,
                        lineage_hash TEXT
                    )
                """)
                conn.execute(
                    """INSERT INTO events
                       (id, timestamp, type, payload, status, intent_id)
                       VALUES (?, ?, ?, ?, ?, ?)""",
                    (
                        event_id,
                        time.time(),
                        full_type,
                        json.dumps(data),
                        "pending",
                        rfc_id,
                    ),
                )
                conn.commit()
        except Exception:
            pass  # never block RFC operations due to event emission failure

    # Gap-8: propagate to Hive Bulletin (best-effort)
    _append_to_bulletin(event_type, rfc_id, full_type, BULLETIN_PATH)

    return event_id


def _append_to_bulletin(
    event_type: str,
    rfc_id: str,
    full_type: str,
    bulletin_path: Path = BULLETIN_PATH,
) -> None:
    """Append a one-line RFC lifecycle entry to the Hive Bulletin (Gap-8).

    Never raises — bulletin write failures must not block RFC operations.
    """
    try:
        label = _BULLETIN_LABELS.get(event_type, f"RFC {event_type.upper()}")
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        entry = f"\n- [{timestamp}] **{label}**: {rfc_id} (type={full_type})"
        with open(bulletin_path, "a", encoding="utf-8") as fh:
            fh.write(entry)
    except Exception:
        pass  # never block RFC operations due to bulletin write failure


def recent_rfc_events(limit: int = 20, db_path: Path = HIVE_DB) -> list[dict]:
    """Fetch recent RFC lifecycle events ordered by timestamp desc."""
    if not db_path.exists():
        return []
    try:
        with sqlite3.connect(db_path) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(
                """SELECT id, timestamp, type, payload, intent_id
                   FROM events WHERE type LIKE 'rfc.%'
                   ORDER BY timestamp DESC LIMIT ?""",
                (limit,),
            ).fetchall()
        return [dict(r) for r in rows]
    except Exception:
        return []
