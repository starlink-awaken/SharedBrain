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
# Archetype Store ≡ Module
# 内涵 ≝ {Archetype, Store}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, ArchetypeStore)}
# 功能 ⊢ {Archetype_Store, Init_Archetype, Validate_Store}
# =============================================================================

# ---
# domain: D-Genesis
# layer: organ
# status: active
# Type: Module
# Version: 1.0.0
# Owner: '@Prime'
# Summary: 'Persistent archetype storage with disk-backed SQLite + file system.'
# Tags:
# - archetype
# - persistence
# - genesis
# ---

import json
import logging
import sqlite3
import threading
import time
from pathlib import Path
from typing import Any

_log = logging.getLogger(__name__)

_CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS archetypes (
    archetype_id   TEXT PRIMARY KEY,
    source         TEXT NOT NULL DEFAULT 'evolution',
    content_hash   TEXT,
    created_at     REAL NOT NULL,
    updated_at     REAL NOT NULL,
    meta_json      TEXT
)
"""


class ArchetypeStore:
    """Persistent archetype storage with disk-backed SQLite + file system.

    SQLite stores metadata and index; the file system stores the actual
    archetype content as YAML files under *fs_root*.
    """

    def __init__(
        self,
        db_path: str = "data/db/archetypes.db",
        fs_root: str | None = None,
    ) -> None:
        self._db_path = Path(db_path)
        self._fs_root = Path(fs_root) if fs_root else self._db_path.parent / "archetypes_fs"
        self._lock = threading.Lock()

        self._db_path.parent.mkdir(parents=True, exist_ok=True)
        self._fs_root.mkdir(parents=True, exist_ok=True)

        self._conn = sqlite3.connect(str(self._db_path), check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA journal_mode=WAL")
        self._conn.execute(_CREATE_TABLE_SQL)
        self._conn.commit()

    # ── helpers ───────────────────────────────────────────────────────────────

    def _content_path(self, archetype_id: str) -> Path:
        return self._fs_root / f"{archetype_id}.yaml"

    @staticmethod
    def _render_yaml(content: dict[str, Any]) -> str:
        """Minimal YAML renderer (no PyYAML dependency)."""
        lines = ["# Archetype content — managed by ArchetypeStore", "---"]
        for key, value in content.items():
            if isinstance(value, list):
                lines.append(f"{key}:")
                for item in value:
                    lines.append(f"  - {item!r}")
            elif isinstance(value, dict):
                lines.append(f"{key}:")
                for k, v in value.items():
                    lines.append(f"  {k}: {v!r}")
            else:
                lines.append(f"{key}: {value!r}")
        lines.append("")
        return "\n".join(lines)

    # ── public API ────────────────────────────────────────────────────────────

    def save(
        self,
        archetype_id: str,
        content: dict[str, Any],
        source: str = "evolution",
    ) -> bool:
        """Persist archetype to disk. Returns True on success."""
        now = time.time()
        with self._lock:
            try:
                yaml_text = self._render_yaml(content)
                self._content_path(archetype_id).write_text(yaml_text, encoding="utf-8")

                meta = {k: v for k, v in content.items() if k != "raw"}
                self._conn.execute(
                    """
                    INSERT INTO archetypes (archetype_id, source, content_hash, created_at, updated_at, meta_json)
                    VALUES (?, ?, ?, ?, ?, ?)
                    ON CONFLICT(archetype_id) DO UPDATE SET
                        source      = excluded.source,
                        content_hash= excluded.content_hash,
                        updated_at  = excluded.updated_at,
                        meta_json   = excluded.meta_json
                    """,
                    (
                        archetype_id,
                        source,
                        str(hash(yaml_text)),
                        now,
                        now,
                        json.dumps(meta, default=str),
                    ),
                )
                self._conn.commit()
                _log.info(
                    "💾 [ArchetypeStore] Saved archetype %s (source=%s)", archetype_id, source
                )
                return True
            except (OSError, sqlite3.Error) as exc:
                _log.error("❌ [ArchetypeStore] Failed to save %s: %s", archetype_id, exc)
                return False

    def load(self, archetype_id: str) -> dict[str, Any] | None:
        """Load archetype from disk."""
        with self._lock:
            row = self._conn.execute(
                "SELECT * FROM archetypes WHERE archetype_id = ?", (archetype_id,)
            ).fetchone()
            if row is None:
                return None
            content_path = self._content_path(archetype_id)
            return {
                "archetype_id": row["archetype_id"],
                "source": row["source"],
                "created_at": row["created_at"],
                "updated_at": row["updated_at"],
                "meta": json.loads(row["meta_json"]) if row["meta_json"] else {},
                "content_file": str(content_path),
                "content_exists": content_path.exists(),
            }

    def list_archetypes(self, source: str | None = None) -> list[dict[str, Any]]:
        """List all persisted archetypes with metadata."""
        with self._lock:
            if source is not None:
                rows = self._conn.execute(
                    "SELECT * FROM archetypes WHERE source = ? ORDER BY updated_at DESC",
                    (source,),
                ).fetchall()
            else:
                rows = self._conn.execute(
                    "SELECT * FROM archetypes ORDER BY updated_at DESC"
                ).fetchall()
            return [
                {
                    "archetype_id": r["archetype_id"],
                    "source": r["source"],
                    "created_at": r["created_at"],
                    "updated_at": r["updated_at"],
                    "meta": json.loads(r["meta_json"]) if r["meta_json"] else {},
                }
                for r in rows
            ]

    def load_all_on_boot(self) -> list[dict[str, Any]]:
        """Load all archetypes from disk — called at system boot."""
        items = self.list_archetypes()
        _log.info("🔄 [ArchetypeStore] Loaded %d archetypes on boot", len(items))
        return items

    def delete(self, archetype_id: str) -> bool:
        """Remove archetype from disk."""
        with self._lock:
            try:
                content_path = self._content_path(archetype_id)
                if content_path.exists():
                    content_path.unlink()
                self._conn.execute("DELETE FROM archetypes WHERE archetype_id = ?", (archetype_id,))
                self._conn.commit()
                _log.info("🗑️ [ArchetypeStore] Deleted archetype %s", archetype_id)
                return True
            except (OSError, sqlite3.Error) as exc:
                _log.error("❌ [ArchetypeStore] Failed to delete %s: %s", archetype_id, exc)
                return False

    def exists(self, archetype_id: str) -> bool:
        """Check if archetype exists on disk."""
        with self._lock:
            row = self._conn.execute(
                "SELECT 1 FROM archetypes WHERE archetype_id = ?", (archetype_id,)
            ).fetchone()
            return row is not None

    def close(self) -> None:
        """Close the underlying database connection."""
        self._conn.close()
