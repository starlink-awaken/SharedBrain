from __future__ import annotations

"""
---
Type: Organ
Status: Active
Layer: D-Excretion
Owner: '@Sisyphus'
Constraint: '[!!] RESOURCE_CLEANUP'
Summary: GarbageCollector — thread-safe expired item collection with scheduling
Tags:
- gc
- cleanup
- excretion
Authority: organs/D-Excretion/AGENTS.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Garbage Collector ≡ Module
# 内涵 ≝ {Garbage, Collector}
# 外延 ≝ {e | e ∈ D-Excretion ∧ implements(e, GarbageCollector)}
# 功能 ⊢ {Garbage_Collector, Init_Garbage, Validate_Collector}
# =============================================================================
import logging
import os
import sqlite3
import threading
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from nucleus.Z_Microkernel.organs.paths import ProjectPaths

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ModuleNotFoundError, ImportError):

    class BaseMembrane:  # type: ignore[no-redef]
        """Minimal stub used when the nucleus is not present."""

        def __init__(self, metadata_path: str = "unknown") -> None:
            self.metadata_path = metadata_path
            self.organ_name = metadata_path.split("/")[-1].replace(".py", "")
            self.organ_id = "stub-id"
            self._status = "active"

        def initialize(self) -> None:
            self._status = "active"

        def shutdown(self) -> None:
            self._status = "inactive"

        def call(self, *a: object, **kw: object) -> dict[str, object]:
            return {}

        @property
        def status(self) -> str:
            return getattr(self, "_status", "inactive")

        @status.setter
        def status(self, v: str) -> None:
            self._status = v


_log = logging.getLogger(__name__)


class GarbageCollector(BaseMembrane):
    """Thread-safe garbage collector for the D-Excretion domain.

    Scans registered domains for expired items, removes them, and tracks
    collection statistics.  A background scheduler can be activated with
    :meth:`schedule_collection`.
    """

    def __init__(self, root: Path | None = None) -> None:
        super().__init__(metadata_path="organs/D-Excretion/organs/garbage_collector.py")
        self.root = Path(root or os.environ.get("BOS_ROOT", "."))
        self.archive_dir = self.root / "data/db/organs/excretion/archives"
        self.archive_dir.mkdir(parents=True, exist_ok=True)

        self._lock = threading.Lock()
        self._stats: dict[str, Any] = {
            "collected_total": 0,
            "last_run": None,
            "next_run": None,
        }
        self._scheduler_thread: threading.Thread | None = None
        self._stop_event = threading.Event()

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _get_db_paths(self, domains: list[str]) -> list[Path]:
        """Map domain names to candidate SQLite database paths."""
        db_map = {
            "D-Memory": self.root / str(ProjectPaths.get_db_path("memory", "traces.db")),
            "D-Economy": self.root / str(ProjectPaths.get_db_path("economy", "metabolic.db")),
            "D-Immunity": self.root / str(ProjectPaths.get_db_path("immunity", "audit_log.db")),
            "D-Excretion": self.root / "data/db/organs/excretion/archives.db",
        }
        return [db_map[d] for d in domains if d in db_map and db_map[d].exists()]

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def scan_expired_items(self, domains: list[str]) -> list[dict]:
        """Scan *domains* for expired / stale items.

        Returns a list of item descriptors::

            [{"id": str, "domain": str, "path": str, "reason": str}, ...]
        """
        expired: list[dict] = []

        for domain in domains:
            db_path = self._get_db_paths([domain])
            for path in db_path:
                try:
                    conn = sqlite3.connect(str(path))
                    conn.row_factory = sqlite3.Row
                    # Look for common TTL / expiry columns
                    tables = conn.execute(
                        "SELECT name FROM sqlite_master WHERE type='table'"
                    ).fetchall()
                    for tbl in tables:
                        tbl_name = tbl["name"]
                        cols = [
                            c["name"]
                            for c in conn.execute(f"PRAGMA table_info({tbl_name})").fetchall()
                        ]
                        if "expires_at" in cols:
                            rows = conn.execute(
                                f"SELECT rowid FROM {tbl_name} WHERE expires_at < ?",
                                (time.time(),),
                            ).fetchall()
                            for r in rows:
                                expired.append(
                                    {
                                        "id": f"{domain}:{tbl_name}:{r['rowid']}",
                                        "domain": domain,
                                        "path": str(path),
                                        "reason": "ttl_expired",
                                    }
                                )
                    conn.close()
                except (sqlite3.Error, KeyError, AttributeError, OSError) as exc:
                    _log.warning("scan_expired_items error in %s: %s", path, exc)

        return expired

    def collect(self, item_ids: list[str]) -> int:
        """Remove items identified by *item_ids*.

        Each id has the form ``"domain:table:rowid"`` as produced by
        :meth:`scan_expired_items`.  Returns the number of items removed.
        """
        removed = 0
        for item_id in item_ids:
            try:
                domain, table, rowid = item_id.split(":", 2)
                db_paths = self._get_db_paths([domain])
                for db_path in db_paths:
                    conn = sqlite3.connect(str(db_path))
                    cursor = conn.execute(f"DELETE FROM {table} WHERE rowid = ?", (int(rowid),))
                    conn.commit()
                    conn.close()
                    removed += cursor.rowcount
            except (sqlite3.Error, ValueError, TypeError, OSError) as exc:
                _log.warning("collect error for item %s: %s", item_id, exc)

        with self._lock:
            self._stats["collected_total"] += removed
            self._stats["last_run"] = datetime.now(UTC).isoformat()

        return removed

    def run_gc_cycle(self, trace_retention_days: int = 30) -> dict:
        """执行一个完整的垃圾回收周期。"""
        import tarfile

        results = {"traces_removed": 0, "trash_archived": False}

        # 1. 清理过期 Trace
        db_paths = self._get_db_paths(["D-Memory"])
        for db_path in db_paths:
            try:
                conn = sqlite3.connect(str(db_path))
                threshold = time.time() - (trace_retention_days * 86400)
                cursor = conn.execute("DELETE FROM neural_traces WHERE timestamp < ?", (threshold,))
                conn.commit()
                results["traces_removed"] += cursor.rowcount
                conn.close()
            except (sqlite3.Error, KeyError, AttributeError, OSError) as e:
                _log.warning(f"Failed to clean traces in {db_path}: {e}")

        # 2. 压缩并清理 .trash
        trash_dir = self.root / ".trash"
        if trash_dir.exists() and any(trash_dir.iterdir()):
            archive_name = f"trash_{datetime.now().strftime('%Y%m%d_%H%M%S')}.tar.gz"
            archive_path = self.archive_dir / archive_name

            try:
                with tarfile.open(str(archive_path), "w:gz") as tar:
                    tar.add(str(trash_dir), arcname=".trash")

                # 清理 .trash 目录下的文件
                for item in trash_dir.iterdir():
                    if item.is_file():
                        item.unlink()
                    elif item.is_dir():
                        import shutil

                        shutil.rmtree(item)
                results["trash_archived"] = True
            except (OSError, ImportError, KeyError, AttributeError) as e:
                _log.error(f"Failed to archive .trash: {e}")

        return results

    def schedule_collection(self, interval_seconds: int = 3600) -> None:
        """Start a background thread that runs :meth:`scan_expired_items` and
        :meth:`collect` for all known domains every *interval_seconds* seconds.

        Calling this method again replaces the existing schedule.
        """
        self._stop_event.set()  # stop existing scheduler if any
        if self._scheduler_thread and self._scheduler_thread.is_alive():
            self._scheduler_thread.join(timeout=5)

        self._stop_event.clear()

        all_domains = ["D-Memory", "D-Economy", "D-Immunity", "D-Excretion"]

        def _worker() -> None:
            while not self._stop_event.wait(timeout=interval_seconds):
                try:
                    expired = self.scan_expired_items(all_domains)
                    if expired:
                        ids = [item["id"] for item in expired]
                        self.collect(ids)
                    with self._lock:
                        next_ts = time.time() + interval_seconds
                        self._stats["next_run"] = datetime.fromtimestamp(
                            next_ts, tz=UTC
                        ).isoformat()
                except (KeyError, AttributeError) as exc:
                    _log.error("Scheduled GC cycle failed: %s", exc)

        with self._lock:
            next_ts = time.time() + interval_seconds
            self._stats["next_run"] = datetime.fromtimestamp(next_ts, tz=UTC).isoformat()

        self._scheduler_thread = threading.Thread(
            target=_worker, daemon=True, name="GarbageCollector-scheduler"
        )
        self._scheduler_thread.start()
        _log.info("GC scheduler started (interval=%ds)", interval_seconds)

    def get_collection_stats(self) -> dict:
        """Return current collection statistics.

        Returns::

            {
                "collected_total": int,
                "last_run": str | None,   # ISO-8601 UTC
                "next_run": str | None,
            }
        """
        with self._lock:
            return dict(self._stats)

    def validate_internal_state(self) -> bool:
        return self.archive_dir.exists()
