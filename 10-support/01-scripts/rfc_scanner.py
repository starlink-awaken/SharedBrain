#!/usr/bin/env python3
"""
RFC Scanner — Unified RFC index builder for SharedBrain (RFC Intelligence Fabric).

Scans all 6 RFC directories, extracts frontmatter, builds dependency graph,
and populates HIVE_CORE.db tables: rfc_records, rfc_dependencies.

Usage:
    python rfc_scanner.py            # scan + print summary
    python rfc_scanner.py --refresh  # rebuild HIVE_CORE.db index
"""

from __future__ import annotations

import json
import re
import sqlite3
import time
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HIVE_DB = ROOT / "HIVE_CORE.db"

# All RFC directory locations (updated to new 03-areas layout post-refactor 16f8233a)
RFC_DIRS: list[tuple[Path, str]] = [
    (ROOT / "06-context/03-areas/rfc/active", "context-active"),
    (ROOT / "06-context/03-areas/rfc/drafts", "context-drafts"),
    (ROOT / "06-context/03-areas/rfc/sealed", "sealed"),
    (ROOT / "06-context/03-areas/rfc/archive", "archive"),
]

# RFC Pack directories (recurse into packs/ subdirs)
RFC_PACKS_DIR = ROOT / "06-context/03-areas/rfc/packs"

# RFC ID pattern — RFC-NNN or RFC-OPT-NNN
RFC_ID_RE = re.compile(r"RFC-[A-Z0-9-]+")

# Valid lifecycle statuses
ACTIVE_STATUSES = {"DRAFT", "REVIEW", "ACTIVE", "EXECUTING", "WIP", "APPROVED"}


@dataclass
class RFCRecord:
    """Parsed representation of a single RFC file."""

    id: str
    title: str
    status: str
    owner: str
    layer: str
    strategy: str | None
    pack: str | None
    file_path: str                     # repo-relative
    depends_on: list[str] = field(default_factory=list)
    blocks: list[str] = field(default_factory=list)
    cost_ecu: float = 0.0
    created_at: str | None = None
    updated_at: str | None = None
    promoted_at: str | None = None
    completed_at: str | None = None


def _extract_frontmatter(content: str) -> dict:
    """Extract YAML frontmatter fields as a flat string→string dict (no PyYAML dep)."""
    fm: dict = {}
    if not content.startswith("---"):
        return fm
    end = content.find("\n---", 3)
    if end == -1:
        return fm
    block = content[3:end]
    for line in block.splitlines():
        if ":" not in line:
            continue
        key, _, rest = line.partition(":")
        key = key.strip()
        val = rest.strip()
        if val:
            fm[key] = val.strip("'\"")
    return fm


def _extract_list_field(content: str, field_name: str) -> list[str]:
    """Extract a YAML list field like Depends-On or Blocks from frontmatter block."""
    results: list[str] = []
    if not content.startswith("---"):
        return results
    end = content.find("\n---", 3)
    if end == -1:
        return results
    block = content[3:end]

    in_field = False
    for line in block.splitlines():
        stripped = line.strip()
        if stripped.startswith(f"{field_name}:"):
            # Inline value like  Depends-On: [RFC-001, RFC-002]
            inline = stripped[len(field_name) + 1:].strip().strip("[]")
            if inline:
                for item in inline.split(","):
                    val = item.strip().strip("'\"")
                    if RFC_ID_RE.match(val):
                        results.append(val)
            in_field = True
            continue
        if in_field:
            if stripped.startswith("- "):
                val = stripped[2:].strip().strip("'\"")
                if RFC_ID_RE.match(val):
                    results.append(val)
            elif stripped and not stripped.startswith("#"):
                in_field = False
    return results


def _infer_id_from_filename(path: Path) -> str | None:
    """Try to guess RFC-ID from filename like RFC-019-foo.md → RFC-019."""
    m = re.match(r"(RFC-[A-Z0-9-]+?)[-_\s.]", path.name, re.IGNORECASE)
    if m:
        return m.group(1).upper()
    m = re.match(r"(RFC-\d+)", path.name, re.IGNORECASE)
    if m:
        return m.group(1).upper()
    return None


def parse_rfc_file(path: Path, pack: str | None = None) -> RFCRecord | None:
    """Parse a single RFC markdown file into an RFCRecord.  Returns None on failure."""
    try:
        content = path.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return None

    fm = _extract_frontmatter(content)

    # Require at least Type:RFC or a recognisable RFC-ID in the filename / ID field
    file_type = fm.get("Type", "").upper()
    rfc_id = fm.get("ID", "") or _infer_id_from_filename(path) or ""
    if not rfc_id and file_type != "RFC":
        return None

    # Fall back to filename-derived ID
    if not rfc_id:
        rfc_id = _infer_id_from_filename(path) or path.stem.upper()

    title = fm.get("Title", "")
    if not title:
        # Grab first H1
        m = re.search(r"^#\s+(.+)$", content, re.MULTILINE)
        title = m.group(1).strip() if m else path.stem

    status = fm.get("Status", "UNKNOWN").upper()
    owner = fm.get("Owner", "@unknown")
    layer = fm.get("Layer", "")
    strategy = fm.get("Strategy") or None
    pack_val = pack or fm.get("Pack") or None

    depends_on = _extract_list_field(content, "Depends-On")
    blocks = _extract_list_field(content, "Blocks")

    try:
        cost = float(fm.get("Cost-ECU", "0") or "0")
    except ValueError:
        cost = 0.0

    try:
        rel_path = str(path.relative_to(ROOT))
    except ValueError:
        rel_path = str(path)

    return RFCRecord(
        id=rfc_id,
        title=title,
        status=status,
        owner=owner,
        layer=layer,
        strategy=strategy,
        pack=pack_val,
        file_path=rel_path,
        depends_on=depends_on,
        blocks=blocks,
        cost_ecu=cost,
        created_at=fm.get("Created"),
        updated_at=fm.get("Updated"),
        promoted_at=fm.get("Promoted-At"),
        completed_at=fm.get("Completed-At"),
    )


def scan_all() -> list[RFCRecord]:
    """Scan every RFC directory and return deduplicated RFCRecord list."""
    seen_ids: set[str] = set()
    records: list[RFCRecord] = []

    for rfc_dir, _label in RFC_DIRS:
        if not rfc_dir.exists():
            continue
        for md_file in sorted(rfc_dir.glob("*.md")):
            rec = parse_rfc_file(md_file)
            if rec and rec.id not in seen_ids:
                seen_ids.add(rec.id)
                records.append(rec)

    # RFC Packs — recurse one level into packs/
    if RFC_PACKS_DIR.exists():
        for pack_dir in sorted(RFC_PACKS_DIR.iterdir()):
            if not pack_dir.is_dir():
                continue
            pack_name = pack_dir.name
            for md_file in sorted(pack_dir.glob("*.md")):
                rec = parse_rfc_file(md_file, pack=pack_name)
                if rec and rec.id not in seen_ids:
                    seen_ids.add(rec.id)
                    records.append(rec)

    return records


# ── SQLite index ──────────────────────────────────────────────────────────────

def _ensure_tables(conn: sqlite3.Connection) -> None:
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS rfc_records (
            id          TEXT PRIMARY KEY,
            title       TEXT,
            status      TEXT,
            owner       TEXT,
            layer       TEXT,
            strategy    TEXT,
            pack        TEXT,
            file_path   TEXT,
            depends_on  TEXT,
            blocks      TEXT,
            cost_ecu    REAL DEFAULT 0,
            created_at  TEXT,
            updated_at  TEXT,
            promoted_at TEXT,
            completed_at TEXT,
            scanned_at  REAL
        );
        CREATE TABLE IF NOT EXISTS rfc_dependencies (
            rfc_id      TEXT,
            depends_on  TEXT,
            PRIMARY KEY (rfc_id, depends_on)
        );
        CREATE TABLE IF NOT EXISTS rfcs (
            id          TEXT PRIMARY KEY,
            title       TEXT NOT NULL,
            status      TEXT NOT NULL DEFAULT 'DRAFT',
            type        TEXT NOT NULL DEFAULT 'RFC',
            owner       TEXT NOT NULL DEFAULT '@Prime',
            layer       TEXT DEFAULT 'L4',
            created_at  TEXT NOT NULL,
            updated_at  TEXT NOT NULL,
            file_path   TEXT,
            description TEXT
        );
    """)
    conn.commit()


def refresh_index(records: list[RFCRecord], db_path: Path = HIVE_DB) -> None:
    """Rebuild rfc_records + rfc_dependencies + rfcs tables in HIVE_CORE.db.

    WIRE-UP — RFC completion → retro/experience hook
    ─────────────────────────────────────────────────
    When an RFC transitions to DONE status, call ``on_rfc_completed`` so that
    both the ``retros`` DB table and ``experiences.json`` are written.

    Example wire-up (call before or after refresh_index):

        from sys import path as _sys_path
        _sys_path.insert(0, str(ROOT / "08-infrastructure/02-systems/memory"))
        from rfc_retro_hook import on_rfc_completed

        # Compare old vs new status for each record:
        for r in records:
            old_rec = get_record(r.id, db_path)
            old_status = (old_rec or {}).get("status", "")
            if old_status != "DONE" and r.status == "DONE":
                on_rfc_completed(
                    rfc_id=r.id,
                    rfc_data={
                        "title": r.title,
                        "description": r.title,
                        "strategy": r.strategy or "general",
                        "cost_ecu": r.cost_ecu,
                        "file_path": r.file_path,
                    },
                    db_path=db_path,
                )
    """
    now = time.time()
    with sqlite3.connect(db_path) as conn:
        _ensure_tables(conn)
        conn.execute("DELETE FROM rfc_records")
        conn.execute("DELETE FROM rfc_dependencies")
        conn.execute("DELETE FROM rfcs")
        for r in records:
            conn.execute(
                """INSERT INTO rfc_records VALUES
                   (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (
                    r.id, r.title, r.status, r.owner, r.layer,
                    r.strategy, r.pack, r.file_path,
                    json.dumps(r.depends_on), json.dumps(r.blocks),
                    r.cost_ecu, r.created_at, r.updated_at,
                    r.promoted_at, r.completed_at, now,
                ),
            )
            # Sync into PDD rfcs table
            conn.execute(
                """INSERT OR REPLACE INTO rfcs
                   (id, title, status, type, owner, layer, created_at, updated_at, file_path)
                   VALUES (?,?,?,?,?,?,?,?,?)""",
                (
                    r.id, r.title or r.id, r.status or 'DRAFT', 'RFC',
                    r.owner or '@Prime', r.layer or 'L4',
                    r.created_at or '', r.updated_at or '',
                    r.file_path,
                ),
            )
            for dep in r.depends_on:
                conn.execute(
                    "INSERT OR IGNORE INTO rfc_dependencies VALUES (?,?)",
                    (r.id, dep),
                )
        conn.commit()


# ── Public helpers ────────────────────────────────────────────────────────────

def get_record(rfc_id: str, db_path: Path = HIVE_DB) -> dict | None:
    """Fetch a single RFC record from the index cache."""
    if not db_path.exists():
        return None
    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        row = conn.execute(
            "SELECT * FROM rfc_records WHERE id = ?", (rfc_id,)
        ).fetchone()
    return dict(row) if row else None


def get_deps_tree(rfc_id: str, db_path: Path = HIVE_DB, depth: int = 5) -> dict:
    """Return dependency tree for a given RFC-ID (recursive BFS, max depth)."""
    if not db_path.exists():
        return {}
    with sqlite3.connect(db_path) as conn:
        def _fetch_deps(rid: str, visited: set) -> dict:
            if rid in visited or depth <= 0:
                return {}
            visited.add(rid)
            rows = conn.execute(
                "SELECT depends_on FROM rfc_dependencies WHERE rfc_id = ?", (rid,)
            ).fetchall()
            return {row[0]: _fetch_deps(row[0], visited) for row in rows}

        return _fetch_deps(rfc_id, set())


def stats_by_strategy(db_path: Path = HIVE_DB) -> dict:
    """Return RFC counts grouped by strategy domain."""
    if not db_path.exists():
        return {}
    with sqlite3.connect(db_path) as conn:
        rows = conn.execute(
            "SELECT COALESCE(strategy,'(unset)'), COUNT(*) FROM rfc_records GROUP BY strategy"
        ).fetchall()
    return dict(rows)


def stats_by_status(db_path: Path = HIVE_DB) -> dict:
    """Return RFC counts grouped by status."""
    if not db_path.exists():
        return {}
    with sqlite3.connect(db_path) as conn:
        rows = conn.execute(
            "SELECT status, COUNT(*) FROM rfc_records GROUP BY status ORDER BY COUNT(*) DESC"
        ).fetchall()
    return dict(rows)


def stats_by_pack(db_path: Path = HIVE_DB) -> dict[str, list[dict]]:
    """Return RFC records grouped by pack name (dict-per-record for easy .get() access)."""
    if not db_path.exists():
        return {}
    with sqlite3.connect(db_path) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            "SELECT * FROM rfc_records ORDER BY id"
        ).fetchall()
    groups: dict[str, list[dict]] = {}
    for row in rows:
        pack = row["pack"] or "(unset)"
        groups.setdefault(pack, []).append(dict(row))
    return groups


def health_score(rfc: dict) -> int:
    """Return 0-100 staleness score: 100=fresh, 0=very stale (≥200 days old)."""
    from datetime import date
    updated = rfc.get("updated_at") or rfc.get("created_at")
    if not updated:
        return 50
    try:
        days = (date.today() - date.fromisoformat(str(updated)[:10])).days
        return max(0, 100 - days // 2)
    except Exception:
        return 50


# ── CLI entry point ───────────────────────────────────────────────────────────

if __name__ == "__main__":
    import sys

    do_refresh = "--refresh" in sys.argv
    records = scan_all()
    print(f"📋 RFC Scanner — found {len(records)} RFC(s)")

    status_counts: dict = {}
    for r in records:
        status_counts[r.status] = status_counts.get(r.status, 0) + 1

    for status, count in sorted(status_counts.items()):
        print(f"   {status:12s} {count}")

    if do_refresh:
        refresh_index(records)
        print(f"✅ Index refreshed → {HIVE_DB.name}")
