"""RFC & Task management command handlers — RFC Intelligence Fabric (RIF).

Commands:
    rfc                  -- dashboard (grouped by strategy)
    rfc list             -- list all RFCs (filterable by --status)
    rfc show <ID>        -- 360° view: frontmatter + tasks + events + retros
    rfc deps <ID>        -- dependency tree (ASCII)
    rfc approve <ID>     -- DRAFT → REVIEW
    rfc promote <ID>     -- REVIEW → ACTIVE
    rfc start <ID>       -- ACTIVE → EXECUTING
    rfc complete <ID>    -- EXECUTING → DONE (triggers retro + MemRL stub)
    rfc cancel <ID>      -- any → CANCELLED
    rfc stats            -- completion rate / cycle time / ECU
    rfc stats --by-strategy  -- aggregated by Epoch Beta domain
    rfc refresh          -- rebuild HIVE_CORE.db index
    tasks refresh        -- rebuild global-todo.md from RFC index
    tasks scan           -- scan codebase TODOs (delegates to task-scanner.py)
"""

from __future__ import annotations

import json
import logging
import re
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

logger = logging.getLogger(__name__)

# ── RFC-ID validation ─────────────────────────────────────────────────────────
_RFC_ID_RE = re.compile(r"^RFC-[A-Z0-9]{1,20}(-[A-Z0-9]+)*$", re.IGNORECASE)


def _validate_rfc_id(rfc_id: str) -> str:
    """Raise ValueError if rfc_id is not a safe RFC identifier."""
    if not _RFC_ID_RE.match(rfc_id):
        raise ValueError(f"Invalid RFC-ID '{rfc_id}' — must match RFC-[A-Z0-9-]+")
    return rfc_id


# ── Bootstrap sys.path so sibling scripts are importable ──────────────────────
_SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "01-scripts"
if str(_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPTS_DIR))

_ROOT = Path(__file__).resolve().parents[3]

# ── Internal helpers ──────────────────────────────────────────────────────────

def _load_scanner():
    import rfc_scanner  # noqa: PLC0415
    return rfc_scanner


def _load_events():
    import rfc_events  # noqa: PLC0415
    return rfc_events


def _color(text: str, code: str) -> str:
    return f"\033[{code}m{text}\033[0m"


def _green(t: str) -> str:
    return _color(t, "32")


def _red(t: str) -> str:
    return _color(t, "31")


def _yellow(t: str) -> str:
    return _color(t, "33")


def _cyan(t: str) -> str:
    return _color(t, "36")


def _bold(t: str) -> str:
    return _color(t, "1")


STATUS_ICON = {
    "DRAFT": "📝",
    "REVIEW": "🔍",
    "ACTIVE": "✅",
    "EXECUTING": "⚡",
    "DONE": "✔️ ",
    "SEALED": "🔒",
    "CANCELLED": "❌",
    "WIP": "🔧",
    "APPROVED": "👍",
    "UNKNOWN": "❓",
}

# Valid lifecycle transitions
_TRANSITIONS: dict[str, dict[str, str]] = {
    "approve":  {"from": {"DRAFT"},           "to": "REVIEW"},
    "promote":  {"from": {"REVIEW"},          "to": "ACTIVE"},
    "start":    {"from": {"ACTIVE"},          "to": "EXECUTING"},
    "complete": {"from": {"EXECUTING", "ACTIVE"}, "to": "DONE"},
    "cancel":   {"from": {"DRAFT", "REVIEW", "ACTIVE", "EXECUTING", "WIP"}, "to": "CANCELLED"},
}

# ── RFC file frontmatter updater ──────────────────────────────────────────────

def _update_rfc_status(file_path: Path, new_status: str, extra_fields: dict | None = None) -> bool:
    """Update Status: field (and optional extra fields) in an RFC frontmatter block."""
    try:
        content = file_path.read_text(encoding="utf-8")
        if not content.startswith("---"):
            return False
        # Update Status
        content = re.sub(r"^(Status:\s*).*$", rf"\g<1>{new_status}", content, count=1, flags=re.MULTILINE)
        # Update Updated:
        today = datetime.now().strftime("%Y-%m-%d")
        if re.search(r"^Updated:", content, re.MULTILINE):
            content = re.sub(r"^(Updated:\s*).*$", rf"\g<1>'{today}'", content, count=1, flags=re.MULTILINE)
        # Extra fields (e.g. Completed-At, Promoted-At, Cost-ECU)
        if extra_fields:
            for key, val in extra_fields.items():
                pat = rf"^({re.escape(key)}:\s*).*$"
                repl = rf"\g<1>{val}"
                if re.search(pat, content, re.MULTILINE):
                    content = re.sub(pat, repl, content, count=1, flags=re.MULTILINE)
                else:
                    # Append before closing ---
                    content = content.replace("\n---\n", f"\n{key}: {val}\n---\n", 1)
        file_path.write_text(content, encoding="utf-8")
        return True
    except Exception:
        return False


def _find_rfc_file(rfc_id: str) -> Path | None:
    """Find the markdown file for a given RFC-ID by scanning all dirs."""
    scanner = _load_scanner()
    for rfc_dir, _ in scanner.RFC_DIRS:
        for md in rfc_dir.glob("*.md"):
            if rfc_id.upper() in md.name.upper():
                return md
        if rfc_dir.exists():
            # Also check frontmatter ID field
            for md in rfc_dir.glob("*.md"):
                try:
                    content = md.read_text(encoding="utf-8")
                    fm = scanner._extract_frontmatter(content)
                    if fm.get("ID", "").upper() == rfc_id.upper():
                        return md
                except Exception:
                    pass
    return None


def _transition(rfc_id: str, action: str) -> str:
    """Perform a lifecycle transition on an RFC, updating its frontmatter."""
    events = _load_events()
    rule = _TRANSITIONS.get(action)
    if not rule:
        return _red(f"Unknown action: {action}")

    rec = _load_scanner().get_record(rfc_id.upper())
    if not rec:
        # Try to find file directly (index may be stale)
        md_path = _find_rfc_file(rfc_id)
        if not md_path:
            return _red(f"RFC {rfc_id} not found. Run: brain rfc refresh")
        # Parse status from file
        scanner = _load_scanner()
        content = md_path.read_text(encoding="utf-8")
        fm = scanner._extract_frontmatter(content)
        current_status = fm.get("Status", "UNKNOWN").upper()
        file_path = md_path
    else:
        current_status = rec.get("status", "UNKNOWN").upper()
        file_path = _ROOT / rec["file_path"]

    if current_status not in rule["from"]:
        allowed = " | ".join(sorted(rule["from"]))
        return _red(
            f"Cannot {action} RFC {rfc_id}: current status is {current_status}. "
            f"Expected one of: {allowed}"
        )

    new_status = rule["to"]
    extra: dict = {}
    today = f"'{datetime.now().strftime('%Y-%m-%d')}'"

    if action == "approve":
        extra["Promoted-At"] = today
    elif action == "complete":
        extra["Completed-At"] = today
        # Best-effort ECU aggregation
        extra["Cost-ECU"] = _aggregate_ecu(rfc_id)

    if not _update_rfc_status(file_path, new_status, extra):
        return _red(f"Failed to update {file_path}")

    events.emit(
        {"approve": "promoted", "promote": "promoted", "start": "started",
         "complete": "completed", "cancel": "cancelled"}.get(action, action),
        rfc_id.upper(),
    )

    # Auto-trigger retro stub on completion
    if action == "complete":
        _write_retro_stub(rfc_id)
        # ── Gap-4: MemRL experience + SkillForge distiller ────────────────────
        rec_data = _load_scanner().get_record(rfc_id.upper()) or {}
        _write_memrl_experience(
            rfc_id=rfc_id.upper(),
            title=rec_data.get("title", ""),
            cost_ecu=float(extra.get("Cost-ECU", 0.0)),
        )
        _trigger_skillforge_distiller()
        events.emit("gene_distilled", rfc_id.upper())

    # Refresh index
    try:
        scanner = _load_scanner()
        records = scanner.scan_all()
        scanner.refresh_index(records)
    except Exception:
        pass

    return _green(f"✓ {rfc_id} → {new_status}")


def _aggregate_ecu(rfc_id: str) -> float:
    """Sum ECU transactions tagged with this RFC-ID from HIVE_CORE.db."""
    db_path = _ROOT / "HIVE_CORE.db"
    if not db_path.exists():
        return 0.0
    try:
        import sqlite3
        with sqlite3.connect(db_path) as conn:
            rows = conn.execute(
                "SELECT SUM(amount) FROM ecu_transactions WHERE description LIKE ?",
                (f"%{rfc_id}%",),
            ).fetchone()
        return float(rows[0] or 0.0)
    except Exception:
        return 0.0


def _write_retro_stub(rfc_id: str) -> None:
    """Write a retrospective skeleton to 07-memory/06-learnings/."""
    _validate_rfc_id(rfc_id)
    retro_dir = _ROOT / "07-memory/06-learnings"
    retro_dir.mkdir(parents=True, exist_ok=True)
    today = datetime.now().strftime("%Y%m%d")
    retro_file = retro_dir / f"retro-{rfc_id.lower()}-{today}.md"
    if retro_file.exists():
        return
    content = f"""---
Type: Knowledge
Status: DRAFT
Version: '1.0'
Owner: '@Prime'
Authority: 07-memory/INDEX.md
Created: '{datetime.now().strftime("%Y-%m-%d")}'
Layer: L4
RFC: {rfc_id}
---

# Retrospective: {rfc_id}

## What went well

## What could improve

## Key learnings

## Follow-up actions
"""
    try:
        retro_file.write_text(content, encoding="utf-8")
    except Exception:
        pass


def _write_memrl_experience(rfc_id: str, title: str, cost_ecu: float) -> None:
    """Append an experience entry to 07-memory/06-memrl/experiences.json (best-effort).

    Writes atomically: data → temp file → rename.  Exceptions are caught and
    logged so they never block the ``complete`` lifecycle transition.

    Args:
        rfc_id:   RFC identifier string, e.g. "RFC-019".
        title:    Human-readable RFC title.
        cost_ecu: Aggregated ECU cost for the RFC.
    """
    experiences_path = _ROOT / "07-memory/06-memrl/experiences.json"
    try:
        experiences_path.parent.mkdir(parents=True, exist_ok=True)

        # Load existing entries (or start fresh)
        if experiences_path.exists():
            try:
                entries: list[dict] = json.loads(experiences_path.read_text(encoding="utf-8"))
                if not isinstance(entries, list):
                    entries = []
            except Exception:
                entries = []
        else:
            entries = []

        today = datetime.now(tz=timezone.utc).strftime("%Y%m%d")
        new_entry: dict = {
            "id": f"exp-rfc-{rfc_id.lower()}-{today}",
            "intent_id": rfc_id.upper(),
            "action": f"Complete {rfc_id.upper()}: {title}",
            "result": f"RFC completed. Retro written. ECU cost: {cost_ecu}",
            "feedback": 0.9,
            "utility": 0.85,
            "duration_seconds": 0.0,
            "created_at": datetime.now(tz=timezone.utc).isoformat(),
        }
        entries.append(new_entry)

        # Atomic write: temp file in same directory → rename
        tmp_fd, tmp_path_str = tempfile.mkstemp(
            dir=str(experiences_path.parent), suffix=".json.tmp"
        )
        tmp_path = Path(tmp_path_str)
        try:
            with open(tmp_fd, "w", encoding="utf-8") as fh:
                json.dump(entries, fh, indent=2, ensure_ascii=False)
                fh.write("\n")
            tmp_path.replace(experiences_path)
        except Exception:
            try:
                tmp_path.unlink(missing_ok=True)
            except Exception:
                pass
            raise

    except Exception as exc:
        logger.warning("MemRL experience write failed (non-fatal): %s", exc)


def _trigger_skillforge_distiller() -> None:
    """Launch skillforge_distiller.py as a non-blocking subprocess (best-effort).

    Logs a warning if the distiller script is not found; never raises.
    """
    distiller_path = _ROOT / "07-memory/06-learnings/skillforge_distiller.py"
    if not distiller_path.exists():
        logger.warning("SkillForge distiller not found at %s — skipping", distiller_path)
        return
    try:
        subprocess.Popen(
            [sys.executable, str(distiller_path)],
            cwd=str(_ROOT),
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    except Exception as exc:
        logger.warning("SkillForge distiller launch failed (non-fatal): %s", exc)


# ── Command handlers ──────────────────────────────────────────────────────────

def _rfc_dashboard(args: list[str], ctx: dict) -> str:
    """./brain rfc  — default dashboard grouped by strategy."""
    try:
        scanner = _load_scanner()
        records = scanner.scan_all()
    except Exception as e:
        return _red(f"Scanner error: {e}")

    if not records:
        return "No RFC files found."

    # Group by strategy
    groups: dict[str, list] = {}
    for r in records:
        key = r.strategy or "(unset)"
        groups.setdefault(key, []).append(r)

    lines = [_bold("📋 RFC Dashboard"), ""]
    total = len(records)
    done = sum(1 for r in records if r.status == "DONE")
    active = sum(1 for r in records if r.status in ("ACTIVE", "EXECUTING"))
    lines.append(f"  Total: {total}  |  Active: {active}  |  Done: {done}")
    lines.append("")

    for strategy, recs in sorted(groups.items()):
        lines.append(_cyan(f"▸ {strategy}"))
        for r in sorted(recs, key=lambda x: x.id):
            icon = STATUS_ICON.get(r.status, "❓")
            dep_note = f"  [deps: {','.join(r.depends_on)}]" if r.depends_on else ""
            lines.append(f"  {icon} {_bold(r.id):20s}  {r.status:12s}  {r.title[:50]}{dep_note}")
        lines.append("")

    lines.append(_yellow("  Run: brain rfc show <RFC-ID>  for 360° view"))
    return "\n".join(lines)


def _rfc_list(args: list[str], ctx: dict) -> str:
    """./brain rfc list [--status STATUS]"""
    try:
        scanner = _load_scanner()
        records = scanner.scan_all()
    except Exception as e:
        return _red(f"Scanner error: {e}")

    # Filter by status if requested
    status_filter: str | None = None
    if "--status" in args:
        idx = args.index("--status")
        if idx + 1 < len(args):
            status_filter = args[idx + 1].upper()

    filtered = [r for r in records if not status_filter or r.status == status_filter]

    if not filtered:
        return f"No RFCs found{' with status ' + status_filter if status_filter else ''}."

    lines = []
    for r in sorted(filtered, key=lambda x: x.id):
        icon = STATUS_ICON.get(r.status, "❓")
        lines.append(f"  {icon} {r.id:15s}  {r.status:12s}  {r.title[:55]}")
    return "\n".join(lines)


def _rfc_show(args: list[str], ctx: dict) -> str:
    """./brain rfc show <RFC-ID>  — 360° view."""
    if not args:
        return "Usage: brain rfc show <RFC-ID>"
    rfc_id = args[0].upper()

    try:
        scanner = _load_scanner()
    except Exception as e:
        return _red(f"Scanner error: {e}")

    rec = scanner.get_record(rfc_id)
    if not rec:
        # Rebuild index first
        try:
            records = scanner.scan_all()
            scanner.refresh_index(records)
            rec = scanner.get_record(rfc_id)
        except Exception:
            pass
    if not rec:
        return _red(f"RFC {rfc_id} not found. Try: brain rfc refresh")

    import json as _json
    lines = [_bold(f"RFC: {rec['id']}"), "=" * 50]
    lines.append(f"  Title   : {rec['title']}")
    lines.append(f"  Status  : {STATUS_ICON.get(rec['status'], '❓')} {rec['status']}")
    lines.append(f"  Owner   : {rec['owner']}")
    lines.append(f"  Layer   : {rec['layer']}")
    lines.append(f"  Strategy: {rec['strategy'] or '(unset)'}")
    lines.append(f"  Pack    : {rec['pack'] or '(none)'}")
    lines.append(f"  File    : {rec['file_path']}")
    lines.append(f"  Created : {rec['created_at'] or '?'}")
    lines.append(f"  Cost ECU: {rec['cost_ecu']}")

    deps = _json.loads(rec.get("depends_on") or "[]")
    if deps:
        lines.append(f"  Depends : {', '.join(deps)}")

    # Related retros
    retro_dir = _ROOT / "07-memory/06-learnings"
    retros = sorted(retro_dir.glob(f"*{rfc_id.lower()}*.md")) if retro_dir.exists() else []
    if retros:
        lines.append("\n  📚 Retrospectives:")
        for rt in retros:
            lines.append(f"     • {rt.name}")

    # Recent events
    try:
        events = _load_events()
        evts = [e for e in events.recent_rfc_events(limit=50) if e.get("intent_id") == rfc_id]
        if evts:
            lines.append("\n  📡 Events:")
            for ev in evts[:5]:
                ts = datetime.fromtimestamp(ev["timestamp"]).strftime("%Y-%m-%d %H:%M")
                lines.append(f"     • {ts}  {ev['type']}")
    except Exception:
        pass

    return "\n".join(lines)


def _rfc_deps(args: list[str], ctx: dict) -> str:
    """./brain rfc deps <RFC-ID>"""
    if not args:
        return "Usage: brain rfc deps <RFC-ID>"
    rfc_id = args[0].upper()

    try:
        scanner = _load_scanner()
        tree = scanner.get_deps_tree(rfc_id)
    except Exception as e:
        return _red(f"Scanner error: {e}")

    if not tree:
        return f"{rfc_id}: no dependencies."

    def _render(node: dict, prefix: str = "") -> list[str]:
        lines = []
        items = list(node.items())
        for i, (dep_id, subtree) in enumerate(items):
            connector = "└── " if i == len(items) - 1 else "├── "
            lines.append(f"{prefix}{connector}{dep_id}")
            ext = "    " if i == len(items) - 1 else "│   "
            lines.extend(_render(subtree, prefix + ext))
        return lines

    out = [_bold(f"Dependency tree: {rfc_id}")]
    out.extend(_render(tree))
    return "\n".join(out)


def _rfc_stats(args: list[str], ctx: dict) -> str:
    """./brain rfc stats [--by-strategy]"""
    try:
        scanner = _load_scanner()
        records = scanner.scan_all()
        scanner.refresh_index(records)
    except Exception as e:
        return _red(f"Scanner error: {e}")

    total = len(records)
    done = [r for r in records if r.status == "DONE"]
    active = [r for r in records if r.status in ("ACTIVE", "EXECUTING")]
    draft = [r for r in records if r.status in ("DRAFT", "WIP")]
    total_ecu = sum(r.cost_ecu for r in records)

    lines = [_bold("📊 RFC Statistics"), ""]
    lines.append(f"  Total RFCs  : {total}")
    lines.append(f"  Done        : {len(done)}")
    lines.append(f"  Active/Exec : {len(active)}")
    lines.append(f"  Draft/WIP   : {len(draft)}")
    lines.append(f"  Total ECU   : {total_ecu:.2f}")
    if total:
        lines.append(f"  Completion  : {100 * len(done) / total:.1f}%")
    lines.append("")

    if "--by-strategy" in args:
        lines.append(_cyan("By Strategy:"))
        by_strategy = scanner.stats_by_strategy()
        for strategy, count in sorted(by_strategy.items(), key=lambda x: -x[1]):
            lines.append(f"  {strategy:20s} {count}")
        lines.append("")

    lines.append(_cyan("By Status:"))
    by_status = scanner.stats_by_status()
    for status, count in sorted(by_status.items(), key=lambda x: -x[1]):
        icon = STATUS_ICON.get(status, "❓")
        lines.append(f"  {icon} {status:12s} {count}")

    return "\n".join(lines)


def _rfc_refresh(args: list[str], ctx: dict) -> str:
    """./brain rfc refresh — rebuild SQLite index."""
    try:
        scanner = _load_scanner()
        records = scanner.scan_all()
        scanner.refresh_index(records)
        return _green(f"✓ Index refreshed — {len(records)} RFC(s) indexed in HIVE_CORE.db")
    except Exception as e:
        return _red(f"Refresh failed: {e}")


def _write_council_report(rfc_id: str, debate_id: str, rfc_title: str = "") -> None:
    """Write a council-report skeleton to 07-memory/06-learnings/.

    The file is created once; subsequent calls on the same rfc_id + date are
    no-ops so re-runs don't clobber an edited report.
    """
    _validate_rfc_id(rfc_id)
    report_dir = _ROOT / "07-memory/06-learnings"
    report_dir.mkdir(parents=True, exist_ok=True)
    today = datetime.now().strftime("%Y%m%d")
    report_file = report_dir / f"council-report-{rfc_id.lower()}-{today}.md"
    if report_file.exists():
        return
    date_str = datetime.now().strftime("%Y-%m-%d")
    content = (
        "---\n"
        "Type: Knowledge\n"
        "Status: DRAFT\n"
        f"Owner: '@Council'\n"
        "Authority: 07-memory/INDEX.md\n"
        f"Created: '{date_str}'\n"
        "Layer: L3\n"
        f"RFC: {rfc_id}\n"
        f"Council-Debate: {debate_id}\n"
        "---\n"
        f"# Council Report: {rfc_id}\n"
        "## Debate Summary\n"
        "## Consensus\n"
        "## Decision\n"
        "## Dissenting Views\n"
    )
    try:
        report_file.write_text(content, encoding="utf-8")
    except Exception:
        pass


def _rfc_approve(args: list[str], ctx: dict) -> str:
    """./brain rfc approve <RFC-ID> [--no-council]

    Transitions the RFC from DRAFT → REVIEW.

    By default (council mode) this also:
    * Starts a DebateManager debate and records the debate-id in the RFC
      frontmatter as ``Council-Debate:``.
    * Writes a council-report skeleton to 07-memory/06-learnings/.
    * Emits ``rfc_events.council_debate_started``.

    Pass ``--no-council`` to skip the Council integration and perform the bare
    status transition (backwards-compatible with the previous behaviour).

    Council failures are best-effort: if DebateManager is unavailable the
    command still completes the status transition and prints a warning.
    """
    if not args:
        return "Usage: brain rfc approve <RFC-ID> [--no-council]"

    positional = [a for a in args if not a.startswith("--")]
    if not positional:
        return "Usage: brain rfc approve <RFC-ID> [--no-council]"
    rfc_id = positional[0].upper()

    # ── --no-council: bare transition, skip DebateManager ────────────────────
    if "--no-council" in args:
        return _transition(rfc_id, "approve")

    # ── Council mode (default) ────────────────────────────────────────────────
    try:
        import importlib.util  # noqa: PLC0415

        _dm_path = _ROOT / "05-actors/05-council/debate-manager.py"
        spec = importlib.util.spec_from_file_location("debate_manager", _dm_path)
        if spec is None or spec.loader is None:
            raise ImportError(f"Cannot load spec from {_dm_path}")
        dm_mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(dm_mod)  # type: ignore[union-attr]
        DebateManager = dm_mod.DebateManager

        # Resolve RFC title for the debate topic
        rfc_title = rfc_id
        try:
            rec = _load_scanner().get_record(rfc_id)
            if rec:
                rfc_title = rec.get("title", rfc_id) or rfc_id
        except Exception:
            pass

        dm = DebateManager()
        debate_id: str = dm.create_debate(topic=rfc_title)

        # Write Council-Debate field into RFC frontmatter (keep current status)
        md_path = _find_rfc_file(rfc_id)
        if md_path:
            try:
                scanner = _load_scanner()
                content = md_path.read_text(encoding="utf-8")
                fm = scanner._extract_frontmatter(content)
                current_status = fm.get("Status", "DRAFT")
            except Exception:
                current_status = "DRAFT"
            _update_rfc_status(md_path, current_status, {"Council-Debate": debate_id})

        # Write council report skeleton
        _write_council_report(rfc_id, debate_id, rfc_title)

        # Emit event (best-effort)
        try:
            events = _load_events()
            events.emit("council_debate_started", rfc_id)
        except Exception:
            pass

    except Exception as exc:
        print(  # noqa: T201
            f"[warn] Council integration unavailable ({exc}); "
            "proceeding with direct approval."
        )

    # Always perform the normal lifecycle transition
    return _transition(rfc_id, "approve")


def _rfc_promote(args: list[str], ctx: dict) -> str:
    if not args:
        return "Usage: brain rfc promote <RFC-ID>"
    return _transition(args[0], "promote")


def _rfc_start(args: list[str], ctx: dict) -> str:
    if not args:
        return "Usage: brain rfc start <RFC-ID>"
    return _transition(args[0], "start")


def _rfc_complete(args: list[str], ctx: dict) -> str:
    if not args:
        return "Usage: brain rfc complete <RFC-ID>"
    return _transition(args[0], "complete")


def _rfc_cancel(args: list[str], ctx: dict) -> str:
    if not args:
        return "Usage: brain rfc cancel <RFC-ID>"
    return _transition(args[0], "cancel")


# ── Tasks sub-commands ────────────────────────────────────────────────────────

def _tasks_refresh(args: list[str], ctx: dict) -> str:
    """./brain tasks refresh — rebuild global-todo.md from task-scanner.py."""
    scanner_path = _SCRIPTS_DIR / "task-scanner.py"
    if not scanner_path.exists():
        return _red(f"task-scanner.py not found at {scanner_path}")
    result = subprocess.run(
        [sys.executable, str(scanner_path)],
        capture_output=True, text=True, cwd=str(_ROOT)
    )
    if result.returncode == 0:
        return _green(f"✓ global-todo.md refreshed\n{result.stdout.strip()}")
    return _red(f"task-scanner failed:\n{result.stderr}")


def _tasks_scan(args: list[str], ctx: dict) -> str:
    """./brain tasks scan — delegate to task-scanner.py."""
    return _tasks_refresh(args, ctx)


# ── RFC sub-command router ────────────────────────────────────────────────────

_RFC_SUB: dict[str, any] = {
    "list":     _rfc_list,
    "show":     _rfc_show,
    "deps":     _rfc_deps,
    "approve":  _rfc_approve,
    "promote":  _rfc_promote,
    "start":    _rfc_start,
    "complete": _rfc_complete,
    "cancel":   _rfc_cancel,
    "stats":    _rfc_stats,
    "refresh":  _rfc_refresh,
    # Aliases
    "ls":       _rfc_list,
    "stat":     _rfc_stats,
}


def _rfc_router(args: list[str], ctx: dict) -> str:
    if not args:
        return _rfc_dashboard(args, ctx)
    sub = args[0].lower()
    handler = _RFC_SUB.get(sub)
    if handler:
        return handler(args[1:], ctx)
    # Unknown sub → treat as RFC-ID shorthand for show
    if re.match(r"RFC-", args[0], re.IGNORECASE):
        return _rfc_show(args, ctx)
    return _rfc_dashboard(args, ctx)


# ── Public command registry ───────────────────────────────────────────────────

TASKS_COMMANDS: dict[str, any] = {
    # RFC management
    "rfc": _rfc_router,
    "proposal": _rfc_router,
    "提案": _rfc_router,
    # Task management
    "tasks":    lambda a, c: _tasks_refresh(a, c),
    "task-scan": _tasks_scan,
    "任务扫描": _tasks_scan,
}
