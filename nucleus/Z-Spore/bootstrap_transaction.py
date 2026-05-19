from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-GN01-01_differentiation_protocol.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Bootstrap Transaction ≡ Module
# 内涵 ≝ {Bootstrap, Transaction}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, BootstrapTransaction)}
# 功能 ⊢ {Bootstrap_Transaction, Init_Bootstrap, Validate_Transaction}
# =============================================================================

# ---
# domain: Z-Spore
# layer: nucleus
# status: active
# ---

"""
Transactional wrapper for genesis bootstrap operations.

Provides pre-bootstrap state snapshots, atomic link creation,
verification, rollback on failure, and event notifications.
"""

import json
import logging
import os
import threading
import time
import uuid
from collections.abc import Callable
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

_log = logging.getLogger(__name__)


@dataclass
class BootstrapSnapshot:
    """Point-in-time capture of symlink state."""

    snapshot_id: str
    timestamp: float
    links: dict[str, str]  # target_path → source_path
    status: str  # "created", "verified", "applied", "rolled_back"
    errors: list[str] = field(default_factory=list)


@dataclass
class TransactionResult:
    """Outcome of a bootstrap transaction execution."""

    success: bool
    snapshot: BootstrapSnapshot
    created_links: int
    updated_links: int
    failed_links: int
    duration: float
    rollback_available: bool


class BootstrapTransaction:
    """Transactional wrapper for genesis bootstrap operations.

    Provides:
    1. Pre-bootstrap state snapshot (capture current symlink state)
    2. Atomic link creation (all-or-nothing semantics)
    3. Verification after apply (check all links resolve correctly)
    4. Rollback on failure (restore previous state)
    5. Event notifications (bootstrap_started, link_created,
       bootstrap_completed, rollback)
    """

    def __init__(self, root_path: str | Path | None = None) -> None:
        self._root = Path(root_path) if root_path else Path.cwd()
        self._lock = threading.Lock()
        self._callbacks: dict[str, list[Callable[..., Any]]] = {}
        self._history: list[TransactionResult] = []
        self._current_snapshot: BootstrapSnapshot | None = None
        self._pre_state: dict[str, str | None] = {}
        self._committed = False

    # ------------------------------------------------------------------
    # Transaction lifecycle
    # ------------------------------------------------------------------

    def begin(self) -> BootstrapSnapshot:
        """Take snapshot of current state, prepare for changes."""
        with self._lock:
            all_links = self._scan_symlinks(self._root)
            snapshot = BootstrapSnapshot(
                snapshot_id=uuid.uuid4().hex[:12],
                timestamp=time.time(),
                links=all_links,
                status="created",
            )
            self._current_snapshot = snapshot
            self._pre_state = dict(all_links)
            self._committed = False
            self.emit_event("bootstrap_started", {"snapshot_id": snapshot.snapshot_id})
            _log.info("Transaction begun: snapshot %s", snapshot.snapshot_id)
            return snapshot

    def execute(self, link_map: dict[str, str]) -> TransactionResult:
        """Execute all link operations atomically.

        Args:
            link_map: ``{target_path: source_path}`` – links to create.

        On any failure the already-created links are rolled back.
        """
        with self._lock:
            start = time.perf_counter()
            if self._current_snapshot is None:
                self._current_snapshot = self._make_empty_snapshot()

            # Capture pre-state for the specific paths we will touch
            self._pre_state = self.capture_state([str(p) for p in link_map.keys()])

            created = 0
            updated = 0
            failed = 0
            applied: list[str] = []  # paths successfully modified

            for target_s, source_s in link_map.items():
                target = self._root / target_s
                source = self._root / source_s

                if not source.exists():
                    failed += 1
                    self._current_snapshot.errors.append(f"Source missing: {source_s}")
                    self._rollback_applied(applied, link_map)
                    duration = time.perf_counter() - start
                    self._current_snapshot.status = "rolled_back"
                    result = TransactionResult(
                        success=False,
                        snapshot=self._current_snapshot,
                        created_links=created,
                        updated_links=updated,
                        failed_links=failed,
                        duration=duration,
                        rollback_available=False,
                    )
                    self._history.append(result)
                    self.emit_event("bootstrap_completed", {"success": False})
                    return result

                was_link = target.is_symlink()
                try:
                    target.parent.mkdir(parents=True, exist_ok=True)
                    if target.is_symlink() or target.exists():
                        target.unlink()
                    rel = os.path.relpath(source, target.parent)
                    target.symlink_to(rel)
                    applied.append(target_s)
                    if was_link:
                        updated += 1
                    else:
                        created += 1
                    self.emit_event(
                        "link_created",
                        {"target": target_s, "source": source_s},
                    )
                except OSError as exc:
                    failed += 1
                    self._current_snapshot.errors.append(f"Link failed {target_s}: {exc}")
                    self._rollback_applied(applied, link_map)
                    duration = time.perf_counter() - start
                    self._current_snapshot.status = "rolled_back"
                    result = TransactionResult(
                        success=False,
                        snapshot=self._current_snapshot,
                        created_links=created,
                        updated_links=updated,
                        failed_links=failed,
                        duration=duration,
                        rollback_available=False,
                    )
                    self._history.append(result)
                    self.emit_event("bootstrap_completed", {"success": False})
                    return result

            duration = time.perf_counter() - start
            self._current_snapshot.status = "applied"
            result = TransactionResult(
                success=True,
                snapshot=self._current_snapshot,
                created_links=created,
                updated_links=updated,
                failed_links=0,
                duration=duration,
                rollback_available=True,
            )
            self._history.append(result)
            self.emit_event("bootstrap_completed", {"success": True})
            return result

    def verify(self) -> tuple[bool, list[str]]:
        """Verify all links created in current transaction resolve correctly."""
        with self._lock:
            errors: list[str] = []
            if self._current_snapshot is None:
                return True, errors
            for target_s, source_s in self._current_snapshot.links.items():
                target = self._root / target_s
                if not target.is_symlink():
                    errors.append(f"Not a symlink: {target_s}")
                    continue
                try:
                    resolved = target.resolve()
                    expected = (self._root / source_s).resolve()
                    if resolved != expected:
                        errors.append(
                            f"Wrong target: {target_s} -> {resolved} (expected {expected})"
                        )
                except OSError as exc:
                    errors.append(f"Resolve error {target_s}: {exc}")
            if errors:
                self._current_snapshot.status = "verified"
            else:
                self._current_snapshot.status = "verified"
            return len(errors) == 0, errors

    def commit(self) -> bool:
        """Finalize the transaction, clear rollback data."""
        with self._lock:
            if self._current_snapshot is None:
                return False
            self._pre_state.clear()
            self._committed = True
            _log.info(
                "Transaction committed: %s",
                self._current_snapshot.snapshot_id,
            )
            return True

    def rollback(self) -> bool:
        """Restore previous state from snapshot."""
        with self._lock:
            if self._committed or not self._pre_state:
                return False
            for target_s, old_source in self._pre_state.items():
                target = self._root / target_s
                try:
                    if target.is_symlink() or target.exists():
                        target.unlink()
                    if old_source is not None:
                        old_abs = Path(old_source)
                        if old_abs.is_absolute():
                            rel = os.path.relpath(old_abs, target.parent)
                        else:
                            rel = old_source
                        target.symlink_to(rel)
                except OSError as exc:
                    _log.warning("Rollback failed for %s: %s", target_s, exc)
            if self._current_snapshot:
                self._current_snapshot.status = "rolled_back"
            self.emit_event(
                "rollback", {"snapshot_id": getattr(self._current_snapshot, "snapshot_id", "")}
            )
            return True

    # ------------------------------------------------------------------
    # State management
    # ------------------------------------------------------------------

    def capture_state(self, paths: list[str | Path]) -> dict[str, str | None]:
        """Capture current symlink targets for given paths."""
        state: dict[str, str | None] = {}
        for p in paths:
            full = self._root / p
            if full.is_symlink():
                try:
                    state[str(p)] = os.readlink(full)
                except OSError:
                    state[str(p)] = None
            else:
                state[str(p)] = None
        return state

    def save_snapshot(
        self,
        snapshot: BootstrapSnapshot,
        path: str | Path | None = None,
    ) -> str:
        """Persist snapshot to JSON file."""
        if path is None:
            snap_dir = self._root / "data" / "bootstrap"
            snap_dir.mkdir(parents=True, exist_ok=True)
            path = snap_dir / f"snapshot_{snapshot.snapshot_id}.json"
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(asdict(snapshot), indent=2), encoding="utf-8")
        return str(path)

    def load_snapshot(self, path: str | Path) -> BootstrapSnapshot:
        """Load snapshot from JSON file."""
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
        return BootstrapSnapshot(**raw)

    # ------------------------------------------------------------------
    # Events
    # ------------------------------------------------------------------

    def on_event(self, event_type: str, callback: Callable[..., Any]) -> None:
        """Register event callback."""
        self._callbacks.setdefault(event_type, []).append(callback)

    def emit_event(self, event_type: str, data: dict[str, Any]) -> None:
        """Emit event to registered callbacks."""
        for cb in self._callbacks.get(event_type, []):
            try:
                cb(event_type, data)
            except (OSError, RuntimeError, ValueError):
                _log.exception("Event callback error for %s", event_type)

    # ------------------------------------------------------------------
    # Info
    # ------------------------------------------------------------------

    def get_history(self) -> list[TransactionResult]:
        """Return list of all past transaction results."""
        return list(self._history)

    def get_last_snapshot(self) -> BootstrapSnapshot | None:
        """Return the most recent snapshot, or None."""
        return self._current_snapshot

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _scan_symlinks(self, root: Path) -> dict[str, str]:
        """Walk *root* and return ``{relative_link_path: readlink_target}``."""
        links: dict[str, str] = {}
        if not root.is_dir():
            return links
        try:
            for entry in root.iterdir():
                if entry.is_symlink():
                    try:
                        links[str(entry.relative_to(self._root))] = os.readlink(entry)
                    except (OSError, ValueError):
                        pass
        except PermissionError:
            pass
        return links

    def _make_empty_snapshot(self) -> BootstrapSnapshot:
        return BootstrapSnapshot(
            snapshot_id=uuid.uuid4().hex[:12],
            timestamp=time.time(),
            links={},
            status="created",
        )

    def _rollback_applied(
        self,
        applied: list[str],
        link_map: dict[str, str],
    ) -> None:
        """Undo links that were successfully applied during a failed execute."""
        for target_s in reversed(applied):
            target = self._root / target_s
            try:
                if target.is_symlink() or target.exists():
                    target.unlink()
                old = self._pre_state.get(target_s)
                if old is not None:
                    target.symlink_to(old)
            except OSError as exc:
                _log.warning("Rollback-applied failed for %s: %s", target_s, exc)
