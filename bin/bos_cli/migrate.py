from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Migrate ≡ Module
# 内涵 ≝ {Migrate}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, Migrate)}
# 功能 ⊢ {Init_Migrate, Execute_Migrate, Validate_Migrate}
# =============================================================================

"""
bos migrate — SQLite Schema Migration Tool

Supports:
  bos migrate up               Run all pending migrations
  bos migrate down [N]         Roll back the most recent N migrations (default 1)
  bos migrate status           Show current migration status
  bos migrate create <name>    Create a new migration file template

---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: L0
Summary: B-OS SQLite schema migration manager (M1.9)
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""


import argparse
import re
import sqlite3
import sys
from datetime import UTC, datetime
from pathlib import Path

import click

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

# Project root is two levels above this file: bin/bos_cli/ → project root
_PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent

# Default database — uses the primary B-OS state database
_DEFAULT_DB = _PROJECT_ROOT / "data" / "db" / "core" / "bos_state.db"

# Migrations directory
_MIGRATIONS_DIR = _PROJECT_ROOT / "data" / "migrations"

# ---------------------------------------------------------------------------
# Migration version helpers
# ---------------------------------------------------------------------------

_VERSION_RE = re.compile(r"^(\d{4})_(.+)\.sql$")


def _parse_version(filename: str) -> tuple[str, str] | None:
    """Return (version, description) from a migration filename or None."""
    m = _VERSION_RE.match(filename)
    if not m:
        return None
    return m.group(1), m.group(2).replace("_", " ")


def _list_migration_files() -> list[tuple[str, str, Path]]:
    """Return sorted list of (version, description, path) for all *.sql files."""
    if not _MIGRATIONS_DIR.exists():
        return []

    files = []
    for p in sorted(_MIGRATIONS_DIR.glob("*.sql")):
        parsed = _parse_version(p.name)
        if parsed:
            files.append((parsed[0], parsed[1], p))

    return sorted(files, key=lambda x: x[0])


# ---------------------------------------------------------------------------
# Database helpers
# ---------------------------------------------------------------------------


def _connect(db_path: Path) -> sqlite3.Connection:
    """Open (or create) a SQLite connection with WAL mode."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


def _ensure_migrations_table(conn: sqlite3.Connection) -> None:
    """Create the schema_migrations table if it does not exist."""
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS schema_migrations (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            version     TEXT NOT NULL UNIQUE,
            applied_at  TEXT NOT NULL DEFAULT (datetime('now')),
            description TEXT
        )
        """
    )
    conn.commit()


def _applied_versions(conn: sqlite3.Connection) -> set[str]:
    """Return the set of already-applied migration versions."""
    rows = conn.execute("SELECT version FROM schema_migrations ORDER BY version").fetchall()
    return {row["version"] for row in rows}


def _record_migration(conn: sqlite3.Connection, version: str, description: str) -> None:
    ts = datetime.now(tz=UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    conn.execute(
        "INSERT INTO schema_migrations (version, applied_at, description) VALUES (?, ?, ?)",
        (version, ts, description),
    )
    conn.commit()


def _remove_migration_record(conn: sqlite3.Connection, version: str) -> None:
    conn.execute("DELETE FROM schema_migrations WHERE version = ?", (version,))
    conn.commit()


# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------


def cmd_up(db_path: Path, verbose: bool = True) -> int:
    """Apply all pending migrations in version order."""
    conn = _connect(db_path)
    _ensure_migrations_table(conn)
    applied = _applied_versions(conn)
    all_migrations = _list_migration_files()
    pending = [(v, d, p) for v, d, p in all_migrations if v not in applied]

    if not pending:
        _print_ok("✅  Nothing to migrate — database is up to date.")
        conn.close()
        return 0

    for version, description, path in pending:
        sql = path.read_text(encoding="utf-8")
        try:
            conn.executescript(sql)
            _record_migration(conn, version, description)
            _print_ok(f"  ▶  Applied {version}: {description}")
        except sqlite3.Error as exc:
            _print_err(f"  ✗  Failed {version}: {description} — {exc}")
            conn.close()
            return 1

    _print_ok(f"\n✅  {len(pending)} migration(s) applied.")
    conn.close()
    return 0


def cmd_down(db_path: Path, steps: int = 1) -> int:
    """Roll back the most recent *steps* migrations."""
    conn = _connect(db_path)
    _ensure_migrations_table(conn)
    applied = sorted(_applied_versions(conn), reverse=True)

    if not applied:
        _print_ok("⚠️   No migrations to roll back.")
        conn.close()
        return 0

    to_rollback = applied[:steps]

    # Build a map of version → path for down-migrations
    migration_map = {v: (d, p) for v, d, p in _list_migration_files()}

    for version in to_rollback:
        # Look for a corresponding down file: e.g. 0001_description.down.sql
        down_candidates = list(_MIGRATIONS_DIR.glob(f"{version}_*.down.sql"))
        if down_candidates:
            sql = down_candidates[0].read_text(encoding="utf-8")
            try:
                conn.executescript(sql)
            except sqlite3.Error as exc:
                _print_err(f"  ✗  Rollback script failed for {version}: {exc}")
                conn.close()
                return 1
        else:
            _print_warn(
                f"  ⚠️   No down-migration for {version} — "
                "only removing version record (schema not reversed)."
            )

        _remove_migration_record(conn, version)
        desc = migration_map.get(version, ("", None))[0]
        _print_ok(f"  ◀  Rolled back {version}: {desc}")

    _print_ok(f"\n✅  {len(to_rollback)} migration(s) rolled back.")
    conn.close()
    return 0


def cmd_status(db_path: Path) -> int:
    """Show the status of all known migrations."""
    conn = _connect(db_path)
    _ensure_migrations_table(conn)
    applied = _applied_versions(conn)
    all_migrations = _list_migration_files()
    conn.close()

    if not all_migrations:
        _print_warn("⚠️   No migration files found in data/migrations/")
        return 0

    # Header
    w = 6
    click.echo(f"\n{'Version':>{w}}  {'Status':<10}  Description")
    click.echo("-" * 60)

    for version, description, _ in all_migrations:
        status = "✅ applied" if version in applied else "⏳ pending"
        click.echo(f"{version:>{w}}  {status:<10}  {description}")

    pending_count = sum(1 for v, _, __ in all_migrations if v not in applied)
    applied_count = len(applied)
    click.echo(f"\n  Applied: {applied_count}   Pending: {pending_count}")
    return 0


def cmd_create(name: str) -> int:
    """Create a new timestamped migration file template."""
    if not name:
        _print_err("Error: migration name is required.")
        return 1

    _MIGRATIONS_DIR.mkdir(parents=True, exist_ok=True)
    all_migrations = _list_migration_files()

    # Determine next version number
    if all_migrations:
        last_version = int(all_migrations[-1][0])
        next_version = f"{last_version + 1:04d}"
    else:
        next_version = "0001"

    safe_name = re.sub(r"[^a-zA-Z0-9]+", "_", name).strip("_").lower()
    filename = f"{next_version}_{safe_name}.sql"
    filepath = _MIGRATIONS_DIR / filename

    content = (
        f"-- {next_version}: {name}\n"
        f"-- Created: {datetime.now(tz=UTC).strftime('%Y-%m-%dT%H:%M:%SZ')}\n"
        f"-- Description: TODO\n\n"
        f"-- TODO: Add your SQL DDL / DML here\n"
    )
    filepath.write_text(content, encoding="utf-8")
    _print_ok(f"✅  Created migration: {filepath.relative_to(_PROJECT_ROOT)}")
    return 0


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------


def handle_migrate(args: argparse.Namespace) -> None:
    """Dispatch `bos migrate` sub-commands."""
    db_path = Path(getattr(args, "db", None) or _DEFAULT_DB)

    sub = getattr(args, "migrate_cmd", None)

    if sub == "up":
        rc = cmd_up(db_path)
    elif sub == "down":
        steps = getattr(args, "steps", 1) or 1
        rc = cmd_down(db_path, steps=int(steps))
    elif sub == "status":
        rc = cmd_status(db_path)
    elif sub == "create":
        rc = cmd_create(args.migration_name)
    else:
        _print_err(f"Unknown migrate sub-command: {sub!r}")
        rc = 1

    sys.exit(rc)


def register_migrate_parser(
    subparsers: argparse._SubParsersAction[argparse.ArgumentParser],
) -> None:
    """Register the `migrate` command into an existing argparse subparsers group."""
    migrate_parser = subparsers.add_parser("migrate", help="SQLite schema migration manager")
    migrate_parser.add_argument(
        "--db",
        default=None,
        metavar="PATH",
        help=f"Path to SQLite database (default: {_DEFAULT_DB})",
    )
    migrate_subparsers = migrate_parser.add_subparsers(dest="migrate_cmd", required=True)

    # up
    migrate_subparsers.add_parser("up", help="Apply all pending migrations")

    # down
    down_parser = migrate_subparsers.add_parser(
        "down", help="Roll back the most recent N migrations (default: 1)"
    )
    down_parser.add_argument(
        "steps",
        nargs="?",
        default=1,
        type=int,
        metavar="N",
        help="Number of migrations to roll back",
    )

    # status
    migrate_subparsers.add_parser("status", help="Show migration status")

    # create
    create_parser = migrate_subparsers.add_parser(
        "create", help="Create a new migration file template"
    )
    create_parser.add_argument("migration_name", help="Short name for the migration")


# ---------------------------------------------------------------------------
# Print helpers (no rich dependency — migrate runs offline)
# ---------------------------------------------------------------------------


def _print_ok(msg: str) -> None:
    click.echo(msg)


def _print_err(msg: str) -> None:
    click.echo(msg, err=True)


def _print_warn(msg: str) -> None:
    click.echo(msg)
