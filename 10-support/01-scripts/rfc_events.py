#!/usr/bin/env python3
"""
RFC Events — RFC lifecycle event emitter for SharedBrain.

Writes RFC lifecycle transitions to the existing HIVE_CORE.db events table,
enabling Hive Bulletin and other subscribers to observe RFC state changes.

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

# Canonical event type prefix
_PREFIX = "rfc"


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

    if not db_path.exists():
        # HIVE_CORE.db not yet initialised — log and return (best-effort)
        return event_id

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

    return event_id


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
