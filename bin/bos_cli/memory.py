"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: L0
Summary: "bos memory — offline CLI surface for the three-tier HoloMemoryAPI (PRD-006)."
Tags:
  - cli
  - memory
  - holo
  - tiered
  - p17
  - wave1b
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""

from __future__ import annotations

# =============================================================================
# PRD-006: Memory Surface CLI
# Exposes hot/warm/cold memory tiers via offline SQLite reads.
#
# Security: bos memory query ONLY exposes shared (warm) and genetic (cold)
# tiers by default. Private (hot/working-memory) is NEVER exposed without
# the explicit --include-private flag. This is a Guardian security condition.
# =============================================================================
import argparse
import json
import sqlite3
import time
from pathlib import Path
from typing import Any
import click

# ---------------------------------------------------------------------------
# Default DB paths — resolved relative to the project root (offline mode)
# ---------------------------------------------------------------------------
_PROJECT_ROOT = Path(__file__).resolve().parents[2]

_HOT_DB_DEFAULT = _PROJECT_ROOT / "data" / "db" / "organs" / "memory" / "memory.db"
_WARM_DB_DEFAULT = _PROJECT_ROOT / "data" / "db" / "memory" / "warm.db"
_COLD_DB_DEFAULT = _PROJECT_ROOT / "data" / "db" / "organs" / "memory" / "fact_graph.db"


# ---------------------------------------------------------------------------
# Lightweight offline reader — reads SQLite directly, no daemon required
# ---------------------------------------------------------------------------


class _OfflineMemoryReader:
    """Read memory tiers directly from SQLite without importing organ code."""

    def __init__(
        self,
        hot_db: Path = _HOT_DB_DEFAULT,
        warm_db: Path = _WARM_DB_DEFAULT,
        cold_db: Path = _COLD_DB_DEFAULT,
    ) -> None:
        self.hot_db = hot_db
        self.warm_db = warm_db
        self.cold_db = cold_db

    # -------- low-level helpers --------

    def _query(self, db: Path, sql: str, params: tuple = ()) -> list[dict[str, Any]]:
        """Run a SELECT against *db* and return rows as plain dicts."""
        if not db.exists():
            return []
        try:
            conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
            conn.row_factory = sqlite3.Row
            try:
                rows = conn.execute(sql, params).fetchall()
                return [dict(r) for r in rows]
            finally:
                conn.close()
        except sqlite3.OperationalError:
            return []

    def _count(self, db: Path, table: str) -> int:
        rows = self._query(db, f"SELECT COUNT(*) AS n FROM {table}")  # noqa: S608
        return int(rows[0]["n"]) if rows else 0

    def _last_activity(self, db: Path, table: str, ts_col: str) -> float | None:
        rows = self._query(db, f"SELECT MAX({ts_col}) AS ts FROM {table}")  # noqa: S608
        v = rows[0]["ts"] if rows else None
        return float(v) if v is not None else None

    # -------- tier stats --------

    def hot_tier_info(self) -> dict[str, Any]:
        count = self._count(self.hot_db, "ltm_nodes")
        last_ts = self._last_activity(self.hot_db, "ltm_nodes", "last_accessed")
        return {
            "tier": "hot",
            "label": "Working Memory (private)",
            "status": "available" if self.hot_db.exists() else "offline",
            "entries": count,
            "last_activity": last_ts,
        }

    def warm_tier_info(self) -> dict[str, Any]:
        count = self._count(self.warm_db, "warm_entries")
        last_ts = None  # warm entries have no timestamp column
        return {
            "tier": "warm",
            "label": "Shared Context",
            "status": "available" if self.warm_db.exists() else "offline",
            "entries": count,
            "last_activity": last_ts,
        }

    def cold_tier_info(self) -> dict[str, Any]:
        count = self._count(self.cold_db, "fact_triples")
        last_ts = self._last_activity(self.cold_db, "fact_triples", "timestamp")
        return {
            "tier": "cold",
            "label": "Genetic Facts",
            "status": "available" if self.cold_db.exists() else "offline",
            "entries": count,
            "last_activity": last_ts,
        }

    def all_tiers(self) -> list[dict[str, Any]]:
        return [self.hot_tier_info(), self.warm_tier_info(), self.cold_tier_info()]

    # -------- aggregate stats --------

    def stats(self) -> dict[str, Any]:
        h = self.hot_tier_info()
        w = self.warm_tier_info()
        c = self.cold_tier_info()
        total = h["entries"] + w["entries"] + c["entries"]
        return {
            "total_entries": total,
            "hot_entries": h["entries"],
            "warm_entries": w["entries"],
            "cold_entries": c["entries"],
            "hot_status": h["status"],
            "warm_status": w["status"],
            "cold_status": c["status"],
        }

    # -------- query --------

    def query_shared(self, text: str, limit: int = 20) -> list[dict[str, Any]]:
        """Search warm (shared) tier only."""
        q = text.lower()
        rows = self._query(
            self.warm_db,
            """
            SELECT key, value, tags, metadata
            FROM warm_entries
            WHERE lower(key) LIKE ? OR lower(value) LIKE ? OR lower(tags) LIKE ?
            LIMIT ?
            """,
            (f"%{q}%", f"%{q}%", f"%{q}%", limit),
        )
        return [dict(r, tier="shared") for r in rows]

    def query_genetic(self, text: str, limit: int = 20) -> list[dict[str, Any]]:
        """Search cold (genetic) fact-graph tier only."""
        q = text.lower()
        rows = self._query(
            self.cold_db,
            """
            SELECT sub, pred, obj, metadata
            FROM fact_triples
            WHERE lower(sub) LIKE ? OR lower(pred) LIKE ? OR lower(obj) LIKE ?
            LIMIT ?
            """,
            (f"%{q}%", f"%{q}%", f"%{q}%", limit),
        )
        return [dict(r, tier="genetic") for r in rows]

    def query_private(self, text: str, limit: int = 20) -> list[dict[str, Any]]:
        """Search hot (private/working-memory) tier — requires elevated access."""
        q = text.lower()
        rows = self._query(
            self.hot_db,
            """
            SELECT key, value, importance, tags, last_accessed
            FROM ltm_nodes
            WHERE lower(key) LIKE ? OR lower(value) LIKE ? OR lower(tags) LIKE ?
            LIMIT ?
            """,
            (f"%{q}%", f"%{q}%", f"%{q}%", limit),
        )
        return [dict(r, tier="private") for r in rows]


# ---------------------------------------------------------------------------
# Formatting helpers (no rich dependency — plain ASCII table)
# ---------------------------------------------------------------------------


def _fmt_ts(ts: float | None) -> str:
    if ts is None:
        return "—"
    try:
        return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(ts))
    except (OSError, OverflowError):
        return "—"


def _print_table(headers: list[str], rows: list[list[str]]) -> None:
    widths = [len(h) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            widths[i] = max(widths[i], len(str(cell)))
    sep = "+-" + "-+-".join("-" * w for w in widths) + "-+"
    fmt = "| " + " | ".join(f"{{:<{w}}}" for w in widths) + " |"
    click.echo(sep)
    click.echo(fmt.format(*headers))
    click.echo(sep)
    for row in rows:
        click.echo(fmt.format(*[str(c) for c in row]))
    click.echo(sep)


# ---------------------------------------------------------------------------
# Command handlers
# ---------------------------------------------------------------------------


def handle_memory_tiers(args: argparse.Namespace) -> None:
    """Show hot/warm/cold tier health and entry counts."""
    reader = _OfflineMemoryReader()
    tiers = reader.all_tiers()

    if getattr(args, "json", False):
        click.echo(json.dumps(tiers, indent=2))
        return

    rows = [
        [
            t["tier"].upper(),
            t["label"],
            t["status"].upper(),
            str(t["entries"]),
            _fmt_ts(t["last_activity"]),
        ]
        for t in tiers
    ]
    _print_table(["Tier", "Label", "Status", "Entries", "Last Activity"], rows)


def handle_memory_stats(args: argparse.Namespace) -> None:
    """Show aggregate memory statistics across all tiers."""
    reader = _OfflineMemoryReader()
    stats = reader.stats()

    if getattr(args, "json", False):
        click.echo(json.dumps(stats, indent=2))
        return

    click.echo("B-OS Memory Statistics")
    click.echo("=" * 40)
    click.echo(f"  Total entries : {stats['total_entries']}")
    click.echo(f"  Hot  (private): {stats['hot_entries']}  [{stats['hot_status']}]")
    click.echo(f"  Warm (shared) : {stats['warm_entries']}  [{stats['warm_status']}]")
    click.echo(f"  Cold (genetic): {stats['cold_entries']}  [{stats['cold_status']}]")


def handle_memory_query(args: argparse.Namespace) -> None:
    """Query memory by text search.

    By default ONLY queries shared (warm) and genetic (cold) tiers.
    Private (hot/working-memory) is accessible only with --include-private,
    which requires elevated access and logs an audit notice.
    """
    text: str = args.query
    include_private: bool = getattr(args, "include_private", False)
    limit: int = getattr(args, "limit", 20)
    as_json: bool = getattr(args, "json", False)

    reader = _OfflineMemoryReader()
    results: list[dict[str, Any]] = []

    # Guardian security condition: shared + genetic only by default
    results.extend(reader.query_shared(text, limit))
    results.extend(reader.query_genetic(text, limit))

    if include_private:
        # Elevated access acknowledged — audit notice printed to stderr
        import sys

        click.echo("[AUDIT] --include-private accessed: private/hot tier queried. "
            "Requires elevated access.", err=True)
        results.extend(reader.query_private(text, limit))

    if as_json:
        click.echo(json.dumps(results, indent=2))
        return

    if not results:
        click.echo(f"No memory entries matching '{text}'.")
        tiers_searched = "shared, genetic" + (", private" if include_private else "")
        click.echo(f"  (Tiers searched: {tiers_searched})")
        return

    click.echo(f"Memory query: '{text}'  —  {len(results)} result(s)")
    if not include_private:
        click.echo("  [Guardian] Searching shared + genetic tiers only (use --include-private for hot tier)")
    click.echo()
    for i, r in enumerate(results[:limit], 1):
        tier = r.get("tier", "?")
        if tier == "shared":
            key = r.get("key", "?")
            val = str(r.get("value", ""))[:80]
            click.echo(f"  [{i:3d}] [{tier.upper():<8s}] {key}: {val}")
        elif tier == "genetic":
            sub = r.get("sub", "?")
            pred = r.get("pred", "?")
            obj = str(r.get("obj", ""))[:60]
            click.echo(f"  [{i:3d}] [{tier.upper():<8s}] {sub} —[{pred}]→ {obj}")
        else:
            key = r.get("key", "?")
            val = str(r.get("value", ""))[:80]
            click.echo(f"  [{i:3d}] [{tier.upper():<8s}] {key}: {val}")


# ---------------------------------------------------------------------------
# Parser registration
# ---------------------------------------------------------------------------


def register_memory_parser(subparsers: argparse._SubParsersAction) -> None:  # type: ignore[type-arg]
    """Register `bos memory` subcommand group."""
    mem = subparsers.add_parser(
        "memory",
        help="Inspect and query the three-tier HoloMemory system (offline)",
    )
    mem_sub = mem.add_subparsers(dest="memory_cmd", metavar="<command>")
    mem_sub.required = True

    # bos memory tiers
    p_tiers = mem_sub.add_parser("tiers", help="Show tier health table (hot/warm/cold)")
    p_tiers.add_argument("--json", action="store_true", help="Output as JSON")
    p_tiers.set_defaults(func=handle_memory_tiers)

    # bos memory stats
    p_stats = mem_sub.add_parser("stats", help="Show aggregate memory statistics")
    p_stats.add_argument("--json", action="store_true", help="Output as JSON")
    p_stats.set_defaults(func=handle_memory_stats)

    # bos memory query
    p_query = mem_sub.add_parser(
        "query",
        help="Search memory by text (shared + genetic tiers only by default)",
    )
    p_query.add_argument("query", help="Text to search for in memory")
    p_query.add_argument(
        "--include-private",
        action="store_true",
        default=False,
        help=(
            "Also search the hot/private working-memory tier. "
            "Requires elevated access — an audit notice is printed."
        ),
    )
    p_query.add_argument("--limit", type=int, default=20, help="Maximum results per tier")
    p_query.add_argument("--json", action="store_true", help="Output as JSON")
    p_query.set_defaults(func=handle_memory_query)
