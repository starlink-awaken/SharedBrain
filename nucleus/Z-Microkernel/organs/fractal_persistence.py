from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Fractal Persistence ≡ Module
# 内涵 ≝ {Fractal, Persistence}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, FractalPersistence)}
# 功能 ⊢ {Fractal_Persistence, Init_Fractal, Validate_Persistence}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: organ
# status: active
# ---

import json
import logging
import sqlite3
import threading
import time
from dataclasses import dataclass
from pathlib import Path

logger = logging.getLogger(__name__)


@dataclass
class PersistedPattern:
    pattern_id: str
    name: str
    template: str  # JSON-serialized template
    scale: str
    depth: int
    parent_pattern: str | None
    children: str  # JSON-serialized list
    created_at: float
    updated_at: float


@dataclass
class PersistedInstance:
    instance_id: str
    parent_id: str | None
    domain: str
    depth: int
    status: str
    config: str  # JSON-serialized
    children: str  # JSON-serialized
    created_at: float
    updated_at: float


class FractalPersistence:
    """SQLite persistence layer for FractalEngine and RecursiveInstantiator.

    Provides:
    1. Pattern storage (save/load/delete/list)
    2. Instance storage (save/load/delete/list)
    3. Tree reconstruction from persisted state
    4. Crash recovery (restore in-progress instances)
    5. Migration support (export/import)
    """

    def __init__(self, db_path: str | Path | None = None):
        self._db_path = str(db_path) if db_path else ":memory:"
        self._lock = threading.Lock()
        self._conn = sqlite3.connect(self._db_path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA journal_mode=WAL")
        self._conn.execute("PRAGMA foreign_keys=ON")
        self._init_db()

    def _init_db(self) -> None:
        """Create tables if not exist."""
        with self._lock:
            self._conn.executescript("""
                CREATE TABLE IF NOT EXISTS patterns (
                    pattern_id   TEXT PRIMARY KEY,
                    name         TEXT NOT NULL,
                    template     TEXT NOT NULL DEFAULT '{}',
                    scale        TEXT NOT NULL DEFAULT 'meso',
                    depth        INTEGER NOT NULL DEFAULT 0,
                    parent_pattern TEXT,
                    children     TEXT NOT NULL DEFAULT '[]',
                    created_at   REAL NOT NULL,
                    updated_at   REAL NOT NULL
                );
                CREATE TABLE IF NOT EXISTS instances (
                    instance_id  TEXT PRIMARY KEY,
                    parent_id    TEXT,
                    domain       TEXT NOT NULL,
                    depth        INTEGER NOT NULL DEFAULT 0,
                    status       TEXT NOT NULL DEFAULT 'initializing',
                    config       TEXT NOT NULL DEFAULT '{}',
                    children     TEXT NOT NULL DEFAULT '[]',
                    created_at   REAL NOT NULL,
                    updated_at   REAL NOT NULL
                );
                CREATE INDEX IF NOT EXISTS idx_instances_status ON instances(status);
                CREATE INDEX IF NOT EXISTS idx_instances_domain ON instances(domain);
                CREATE INDEX IF NOT EXISTS idx_patterns_scale ON patterns(scale);
            """)

    # ── Pattern operations ──────────────────────────────────────────

    def save_pattern(
        self,
        pattern_id: str,
        name: str,
        template: dict,
        scale: str,
        depth: int = 0,
        parent: str | None = None,
        children: list[str] | None = None,
    ) -> bool:
        now = time.time()
        with self._lock:
            try:
                self._conn.execute(
                    """INSERT OR REPLACE INTO patterns
                       (pattern_id, name, template, scale, depth,
                        parent_pattern, children, created_at, updated_at)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (
                        pattern_id,
                        name,
                        json.dumps(template),
                        scale,
                        depth,
                        parent,
                        json.dumps(children or []),
                        now,
                        now,
                    ),
                )
                self._conn.commit()
                return True
            except sqlite3.Error:
                logger.exception("Failed to save pattern %s", pattern_id)
                return False

    def load_pattern(self, pattern_id: str) -> dict | None:
        with self._lock:
            row = self._conn.execute(
                "SELECT * FROM patterns WHERE pattern_id = ?", (pattern_id,)
            ).fetchone()
        if row is None:
            return None
        return self._row_to_pattern_dict(row)

    def delete_pattern(self, pattern_id: str) -> bool:
        with self._lock:
            cur = self._conn.execute("DELETE FROM patterns WHERE pattern_id = ?", (pattern_id,))
            self._conn.commit()
            return cur.rowcount > 0

    def list_patterns(self, scale: str | None = None) -> list[dict]:
        with self._lock:
            if scale is not None:
                rows = self._conn.execute(
                    "SELECT * FROM patterns WHERE scale = ?", (scale,)
                ).fetchall()
            else:
                rows = self._conn.execute("SELECT * FROM patterns").fetchall()
        return [self._row_to_pattern_dict(r) for r in rows]

    # ── Instance operations ─────────────────────────────────────────

    def save_instance(
        self,
        instance_id: str,
        domain: str,
        depth: int,
        status: str,
        config: dict,
        parent_id: str | None = None,
        children: list[str] | None = None,
    ) -> bool:
        now = time.time()
        with self._lock:
            try:
                self._conn.execute(
                    """INSERT OR REPLACE INTO instances
                       (instance_id, parent_id, domain, depth, status,
                        config, children, created_at, updated_at)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (
                        instance_id,
                        parent_id,
                        domain,
                        depth,
                        status,
                        json.dumps(config),
                        json.dumps(children or []),
                        now,
                        now,
                    ),
                )
                self._conn.commit()
                return True
            except sqlite3.Error:
                logger.exception("Failed to save instance %s", instance_id)
                return False

    def load_instance(self, instance_id: str) -> dict | None:
        with self._lock:
            row = self._conn.execute(
                "SELECT * FROM instances WHERE instance_id = ?", (instance_id,)
            ).fetchone()
        if row is None:
            return None
        return self._row_to_instance_dict(row)

    def delete_instance(self, instance_id: str) -> bool:
        with self._lock:
            cur = self._conn.execute("DELETE FROM instances WHERE instance_id = ?", (instance_id,))
            self._conn.commit()
            return cur.rowcount > 0

    def list_instances(self, status: str | None = None, domain: str | None = None) -> list[dict]:
        clauses: list[str] = []
        params: list[str] = []
        if status is not None:
            clauses.append("status = ?")
            params.append(status)
        if domain is not None:
            clauses.append("domain = ?")
            params.append(domain)

        query = "SELECT * FROM instances"
        if clauses:
            query += " WHERE " + " AND ".join(clauses)

        with self._lock:
            rows = self._conn.execute(query, params).fetchall()
        return [self._row_to_instance_dict(r) for r in rows]

    # ── Recovery ────────────────────────────────────────────────────

    def get_interrupted(self) -> list[dict]:
        """Find instances in 'initializing' or 'running' state (potential crash recovery)."""
        with self._lock:
            rows = self._conn.execute(
                "SELECT * FROM instances WHERE status IN ('initializing', 'running')"
            ).fetchall()
        return [self._row_to_instance_dict(r) for r in rows]

    def rebuild_tree(self, root_id: str | None = None) -> dict:
        """Reconstruct instance tree from persisted data."""
        with self._lock:
            rows = self._conn.execute("SELECT * FROM instances").fetchall()

        instances = {r["instance_id"]: self._row_to_instance_dict(r) for r in rows}

        if root_id is not None:
            if root_id not in instances:
                return {}
            return self._build_subtree(root_id, instances)

        # Find roots (no parent or parent not in dataset)
        roots = [
            iid
            for iid, inst in instances.items()
            if inst["parent_id"] is None or inst["parent_id"] not in instances
        ]
        if not roots:
            return {}
        if len(roots) == 1:
            return self._build_subtree(roots[0], instances)
        return {"roots": [self._build_subtree(rid, instances) for rid in roots]}

    # ── Export / Import ─────────────────────────────────────────────

    def export_all(self) -> dict:
        """Export all patterns and instances as dict."""
        return {
            "patterns": self.list_patterns(),
            "instances": self.list_instances(),
        }

    def import_data(self, data: dict) -> tuple[int, int]:
        """Import patterns and instances. Returns (patterns_imported, instances_imported)."""
        p_count = 0
        i_count = 0
        for p in data.get("patterns", []):
            ok = self.save_pattern(
                pattern_id=p["pattern_id"],
                name=p["name"],
                template=p.get("template", {}),
                scale=p.get("scale", "meso"),
                depth=p.get("depth", 0),
                parent=p.get("parent_pattern"),
                children=p.get("children", []),
            )
            if ok:
                p_count += 1
        for i in data.get("instances", []):
            ok = self.save_instance(
                instance_id=i["instance_id"],
                domain=i["domain"],
                depth=i.get("depth", 0),
                status=i.get("status", "initializing"),
                config=i.get("config", {}),
                parent_id=i.get("parent_id"),
                children=i.get("children", []),
            )
            if ok:
                i_count += 1
        return p_count, i_count

    def get_stats(self) -> dict:
        with self._lock:
            p_count = self._conn.execute("SELECT COUNT(*) FROM patterns").fetchone()[0]
            i_count = self._conn.execute("SELECT COUNT(*) FROM instances").fetchone()[0]
            status_rows = self._conn.execute(
                "SELECT status, COUNT(*) as cnt FROM instances GROUP BY status"
            ).fetchall()
        return {
            "total_patterns": p_count,
            "total_instances": i_count,
            "instances_by_status": {r["status"]: r["cnt"] for r in status_rows},
        }

    def close(self) -> None:
        with self._lock:
            self._conn.close()

    # ── Helpers ─────────────────────────────────────────────────────

    @staticmethod
    def _row_to_pattern_dict(row: sqlite3.Row) -> dict:
        return {
            "pattern_id": row["pattern_id"],
            "name": row["name"],
            "template": json.loads(row["template"]),
            "scale": row["scale"],
            "depth": row["depth"],
            "parent_pattern": row["parent_pattern"],
            "children": json.loads(row["children"]),
            "created_at": row["created_at"],
            "updated_at": row["updated_at"],
        }

    @staticmethod
    def _row_to_instance_dict(row: sqlite3.Row) -> dict:
        return {
            "instance_id": row["instance_id"],
            "parent_id": row["parent_id"],
            "domain": row["domain"],
            "depth": row["depth"],
            "status": row["status"],
            "config": json.loads(row["config"]),
            "children": json.loads(row["children"]),
            "created_at": row["created_at"],
            "updated_at": row["updated_at"],
        }

    @staticmethod
    def _build_subtree(root_id: str, instances: dict[str, dict]) -> dict:
        node = instances.get(root_id)
        if node is None:
            return {}
        result = dict(node)
        child_ids = node.get("children", [])
        result["children"] = [
            FractalPersistence._build_subtree(cid, instances)
            for cid in child_ids
            if cid in instances
        ]
        return result
