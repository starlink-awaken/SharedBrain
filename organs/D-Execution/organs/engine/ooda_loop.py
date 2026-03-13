from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Engineer-WS-F'
Layer: L4
Constraint: '[!!] OODA_AUDIT_TRAIL'
Summary: 'Explicit OODA (Observe-Orient-Decide-Act) audit trail for execution engine with JSON Lines persistence.'
Authority: organs/D-Execution/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# OODAAuditLog ≡ Module
# 内涵 ≝ {Observe, Orient, Decide, Act, Audit}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, OODALoop)}
# 功能 ⊢ {Record_Phase, Get_Trace, Flush_Log, Clear_Trace}
# =============================================================================

import json
import logging
import threading
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import StrEnum
from pathlib import Path
from typing import Any

try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):
    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args, **kwargs): pass

_log = logging.getLogger(__name__)


class OODAPhase(StrEnum):
    """The four phases of the OODA decision loop."""

    OBSERVE = "observe"   # Input perception
    ORIENT = "orient"     # Context building, memory retrieval
    DECIDE = "decide"     # Intent classification, routing decision
    ACT = "act"           # Execution, tool calls


@dataclass
class OODAEntry:
    """A single timestamped audit record for one OODA phase."""

    phase: OODAPhase
    task_id: str
    iteration: int           # Current loop iteration (0-indexed)
    data: dict[str, Any]     # Phase-specific payload
    timestamp: datetime = field(default_factory=lambda: datetime.now(UTC))
    duration_ms: float = 0.0

    def to_json_line(self) -> str:
        """Serialise this entry as a single JSON line for append-only logs."""
        payload = {
            "phase": self.phase.value,
            "task_id": self.task_id,
            "iteration": self.iteration,
            "data": self.data,
            "timestamp": self.timestamp.isoformat(),
            "duration_ms": self.duration_ms,
        }
        return json.dumps(payload, default=str)

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> OODAEntry:
        """Deserialise an entry from a parsed JSON dict."""
        return cls(
            phase=OODAPhase(raw["phase"]),
            task_id=raw["task_id"],
            iteration=raw.get("iteration", 0),
            data=raw.get("data", {}),
            timestamp=datetime.fromisoformat(raw["timestamp"]),
            duration_ms=float(raw.get("duration_ms", 0.0)),
        )


class OODAAuditLog(BaseMembrane):
    """In-memory OODA audit trail with optional JSON Lines persistence.

    Thread-safe.  All writes to ``_entries`` and the flush buffer are
    protected by a reentrant lock.

    Args:
        log_file: Optional path to a ``.jsonl`` file.  When set, ``flush()``
                  appends all buffered entries to this file.
    """

    def __init__(self, log_file: str | None = None) -> None:
        super().__init__()
        self._log_file: Path | None = Path(log_file) if log_file else None
        # task_id → list[OODAEntry]
        self._entries: dict[str, list[OODAEntry]] = defaultdict(list)
        # Entries queued for the next flush
        self._flush_buffer: list[OODAEntry] = []
        self._lock = threading.RLock()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def record(self, entry: OODAEntry) -> None:
        """Append *entry* to the in-memory log and the flush buffer."""
        with self._lock:
            self._entries[entry.task_id].append(entry)
            self._flush_buffer.append(entry)
        _log.debug(
            "OODA [%s] task=%s iter=%d",
            entry.phase.value.upper(),
            entry.task_id,
            entry.iteration,
        )

    def get_trace(self, task_id: str) -> list[OODAEntry]:
        """Return all recorded entries for *task_id* in insertion order."""
        with self._lock:
            return list(self._entries.get(task_id, []))

    def flush(self) -> None:
        """Write buffered entries to ``log_file`` (no-op if not configured).

        Uses append mode so existing log data is preserved.
        Clears the flush buffer after a successful write.
        """
        with self._lock:
            if not self._log_file or not self._flush_buffer:
                return
            lines = [e.to_json_line() for e in self._flush_buffer]
            try:
                self._log_file.parent.mkdir(parents=True, exist_ok=True)
                with self._log_file.open("a", encoding="utf-8") as fh:
                    fh.write("\n".join(lines) + "\n")
                self._flush_buffer.clear()
            except OSError as exc:
                _log.error("OODAAuditLog.flush failed: %s", exc)

    def clear(self, task_id: str) -> None:
        """Remove all in-memory entries for *task_id*."""
        with self._lock:
            self._entries.pop(task_id, None)
            self._flush_buffer = [
                e for e in self._flush_buffer if e.task_id != task_id
            ]

    # ------------------------------------------------------------------
    # Convenience: all-phase summary for a task
    # ------------------------------------------------------------------

    def summarize(self, task_id: str) -> dict[str, Any]:
        """Return a phase-count summary dict for *task_id*."""
        trace = self.get_trace(task_id)
        counts: dict[str, int] = {p.value: 0 for p in OODAPhase}
        total_ms = 0.0
        for entry in trace:
            counts[entry.phase.value] += 1
            total_ms += entry.duration_ms
        return {
            "task_id": task_id,
            "total_entries": len(trace),
            "phases": counts,
            "total_duration_ms": total_ms,
        }

    # ------------------------------------------------------------------
    # Dunder
    # ------------------------------------------------------------------

    def __len__(self) -> int:
        with self._lock:
            return sum(len(v) for v in self._entries.values())

    def __repr__(self) -> str:  # pragma: no cover
        return (
            f"OODAAuditLog(tasks={len(self._entries)}, "
            f"entries={len(self)}, log_file={self._log_file})"
        )
