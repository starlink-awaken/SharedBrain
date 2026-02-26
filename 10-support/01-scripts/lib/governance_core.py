"""governance_core.py — Shared Governance Library for SharedBrain.

Provides:
  - load_config()            : Load .governance-config.json with sensible defaults
  - get_ignored_dirs()       : Set of directory names to skip during scans
  - get_valid_statuses()     : Valid frontmatter Status values
  - get_required_fields()    : Required frontmatter fields
  - get_meta_enforcement_date() / get_meta_references()
  - GovernanceRegistry       : Audit-trail class backed by HIVE_CORE.db
  - get_registry()           : Module-level singleton accessor
"""

import json
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

# ---------------------------------------------------------------------------
# Path constants
# ---------------------------------------------------------------------------
# __file__ = .../10-support/01-scripts/lib/governance_core.py
# parent        = .../10-support/01-scripts/lib/
# parent.parent = .../10-support/01-scripts/          ← config lives here
# parent×3      = .../10-support/
# parent×4      = .../SharedBrain/                    ← HIVE_CORE.db lives here

CONFIG_PATH = Path(__file__).parent.parent / ".governance-config.json"
HIVE_DB_PATH = Path(__file__).parent.parent.parent.parent / "HIVE_CORE.db"


# ---------------------------------------------------------------------------
# Section 2: Configuration helpers
# ---------------------------------------------------------------------------

_config_cache: dict | None = None


def load_config() -> dict:
    """Load governance configuration from .governance-config.json.

    Falls back to hard-coded defaults when the file is absent or malformed,
    so governance scripts can run in any checkout without manual setup.
    """
    global _config_cache
    if _config_cache is not None:
        return _config_cache

    try:
        with open(CONFIG_PATH, encoding="utf-8") as f:
            _config_cache = json.load(f)
        return _config_cache
    except (FileNotFoundError, json.JSONDecodeError):
        _config_cache = {
            "ignored_dirs": [
                ".git", ".venv", "venv", "node_modules", "__pycache__",
                ".brain", ".claude", ".conductor", ".omc", ".obsidian",
                ".vscode", ".idea", ".pytest_cache", ".ruff_cache",
                ".agent", ".gemini", ".serena", ".sisyphus", ".smart-env",
                ".synapse", "09-output", "99-backup", "Archive", "backups",
                ".runtime", ".venv_ppt",
            ],
            "valid_statuses": [
                "ACTIVE", "DRAFT", "ARCHIVED", "DEPRECATED", "WIP", "SEALED",
            ],
            "required_fields": [
                "Status", "Version", "Owner", "Authority",
                "Created", "Layer", "Type",
            ],
            "meta_mechanism_enforcement_date": "2026-02-16",
            "meta_mechanism_references": [
                "06-context/30-areas/rfc/active/"
                "rfc--discussion-to-protocol-mechanism--20260216.md",
                "06-context/30-areas/rfc/active/"
                "pack--egmp-meta-mechanisms--20260216/README.md",
            ],
        }
        return _config_cache


def get_ignored_dirs() -> set:
    """Return the set of directory names that governance scans should skip."""
    return set(load_config().get("ignored_dirs", []))


def get_valid_statuses() -> list:
    """Return the list of recognised frontmatter Status values."""
    return load_config().get("valid_statuses", [])


def get_required_fields() -> list:
    """Return the list of required frontmatter field names."""
    return load_config().get("required_fields", [])


def get_meta_enforcement_date() -> str:
    """Return the ISO date string after which meta-mechanism rules are enforced."""
    return load_config().get("meta_mechanism_enforcement_date", "2026-02-16")


def get_meta_references() -> list:
    """Return canonical RFC paths that define the meta-mechanism protocol."""
    return load_config().get("meta_mechanism_references", [])


# ---------------------------------------------------------------------------
# Section 3: GovernanceRegistry
# ---------------------------------------------------------------------------


class GovernanceRegistry:
    """Governance event registry backed by HIVE_CORE.db.

    Provides register / emit / emit_run_summary / query interface so that
    governance scripts can log their runs and violations as observable,
    auditable events without coupling to any single script's implementation.

    All database operations are wrapped in bare ``except Exception: pass``
    blocks so that a missing or read-only database never crashes a governance
    script that is already in the middle of reporting violations.
    """

    # In-memory map: script_id → {run_id, started_at, meta}
    SCRIPT_REGISTRY: dict = {}

    def __init__(self, db_path: Path | None = None) -> None:
        self.db_path = db_path or HIVE_DB_PATH
        self._ensure_table()

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _get_conn(self) -> sqlite3.Connection:
        """Open a new SQLite connection to HIVE_CORE.db."""
        return sqlite3.connect(str(self.db_path))

    def _ensure_table(self) -> None:
        """Create governance_runs table if it doesn't already exist."""
        try:
            with self._get_conn() as conn:
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS governance_runs (
                        id            TEXT PRIMARY KEY,
                        timestamp     TEXT NOT NULL,
                        script_id     TEXT NOT NULL,
                        event_type    TEXT NOT NULL,
                        files_checked INTEGER DEFAULT 0,
                        violations    INTEGER DEFAULT 0,
                        fixed         INTEGER DEFAULT 0,
                        details       TEXT,
                        status        TEXT DEFAULT 'completed'
                    )
                """)
        except Exception:
            pass  # DB may be read-only or unavailable — fail silently

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def register(self, script_id: str, meta: dict[str, Any] | None = None) -> str:
        """Register a governance script run.

        Stores run metadata in the in-memory SCRIPT_REGISTRY and emits a
        ``governance_run_start`` event to the ``audit_events`` table.

        Returns:
            run_id (str): UUID4 string identifying this run.
        """
        run_id = str(uuid.uuid4())
        GovernanceRegistry.SCRIPT_REGISTRY[script_id] = {
            "run_id": run_id,
            "started_at": datetime.now(timezone.utc).isoformat(),
            "meta": meta or {},
        }
        try:
            with self._get_conn() as conn:
                conn.execute(
                    "INSERT INTO audit_events "
                    "(id, timestamp, event_type, actor, target, details, severity) "
                    "VALUES (?,?,?,?,?,?,?)",
                    (
                        run_id,
                        datetime.now(timezone.utc).isoformat(),
                        "governance_run_start",
                        script_id,
                        "system",
                        json.dumps(meta or {}),
                        "info",
                    ),
                )
        except Exception:
            pass
        return run_id

    def emit(
        self,
        event_type: str,
        payload: dict[str, Any],
        script_id: str = "unknown",
    ) -> str:
        """Emit a single governance event to HIVE_CORE.db ``audit_events``.

        Args:
            event_type: Dot-namespaced event name, e.g. ``governance.violation``.
            payload:    Arbitrary dict; ``target`` and ``severity`` keys are
                        promoted to dedicated columns when present.
            script_id:  Identifier of the calling script (actor).

        Returns:
            event_id (str): UUID4 of the persisted event row.
        """
        event_id = str(uuid.uuid4())
        try:
            with self._get_conn() as conn:
                conn.execute(
                    "INSERT INTO audit_events "
                    "(id, timestamp, event_type, actor, target, details, severity) "
                    "VALUES (?,?,?,?,?,?,?)",
                    (
                        event_id,
                        datetime.now(timezone.utc).isoformat(),
                        event_type,
                        script_id,
                        payload.get("target", ""),
                        json.dumps(payload),
                        payload.get("severity", "info"),
                    ),
                )
        except Exception:
            pass
        return event_id

    def emit_run_summary(
        self,
        script_id: str,
        files_checked: int,
        violations: int,
        fixed: int = 0,
    ) -> None:
        """Persist a run-summary row to both governance_runs and audit_events.

        Args:
            script_id:     Identifier of the governance script.
            files_checked: Total files inspected during the run.
            violations:    Number of violations detected.
            fixed:         Number of violations auto-remediated (default 0).
        """
        run_id = str(uuid.uuid4())
        ts = datetime.now(timezone.utc).isoformat()
        status = "pass" if violations == 0 else "fail"
        try:
            with self._get_conn() as conn:
                conn.execute(
                    "INSERT OR IGNORE INTO governance_runs "
                    "(id, timestamp, script_id, event_type, "
                    " files_checked, violations, fixed, status) "
                    "VALUES (?,?,?,?,?,?,?,?)",
                    (
                        run_id, ts, script_id, "run_summary",
                        files_checked, violations, fixed, status,
                    ),
                )
                conn.execute(
                    "INSERT INTO audit_events "
                    "(id, timestamp, event_type, actor, target, details, severity) "
                    "VALUES (?,?,?,?,?,?,?)",
                    (
                        run_id + "-summary",
                        ts,
                        "governance_run_summary",
                        script_id,
                        status,
                        json.dumps({
                            "files_checked": files_checked,
                            "violations": violations,
                            "fixed": fixed,
                        }),
                        "info" if status == "pass" else "warning",
                    ),
                )
        except Exception:
            pass

    def query(
        self,
        script_id: str | None = None,
        limit: int = 20,
    ) -> list[dict]:
        """Query recent governance run history from governance_runs.

        Args:
            script_id: Optional filter; returns runs for this script only.
            limit:     Maximum number of rows to return (default 20).

        Returns:
            List of dicts representing governance_runs rows, newest first.
            Returns an empty list if the table is unavailable.
        """
        try:
            with self._get_conn() as conn:
                conn.row_factory = sqlite3.Row
                if script_id:
                    rows = conn.execute(
                        "SELECT * FROM governance_runs "
                        "WHERE script_id = ? "
                        "ORDER BY timestamp DESC LIMIT ?",
                        (script_id, limit),
                    ).fetchall()
                else:
                    rows = conn.execute(
                        "SELECT * FROM governance_runs "
                        "ORDER BY timestamp DESC LIMIT ?",
                        (limit,),
                    ).fetchall()
                return [dict(row) for row in rows]
        except Exception:
            return []


# ---------------------------------------------------------------------------
# Section 4: Module-level singleton
# ---------------------------------------------------------------------------

_registry: GovernanceRegistry | None = None


def get_registry() -> GovernanceRegistry:
    """Return (creating if necessary) the module-level GovernanceRegistry singleton."""
    global _registry
    if _registry is None:
        _registry = GovernanceRegistry()
    return _registry
