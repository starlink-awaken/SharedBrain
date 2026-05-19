from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: organs/D-Harness/AGENTS.md
Layer: L3
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Harness Logger ≡ Module
# 内涵 ≝ {Harness, Logger}
# 外延 ≝ {e | e ∈ D-Harness ∧ implements(e, HarnessLogger)}
# 功能 ⊢ {Harness_Logger, Init_Harness, Validate_Logger}
# =============================================================================

"""
---
Type: Engine
Status: Active
Layer: L2
Summary: Structured event logger for HarnessController operations and audit trails.
Owner: bos-core
Version: 1.0.0
Authority: nucleus/Z-Spore/dna/mesh-law-v1.md
---
HarnessLogger records structured events with timestamps, event types, and metadata
for operational observability and audit trails.
"""

import json
import logging
import time
from pathlib import Path

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ImportError, ModuleNotFoundError):

    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, *args: object, **kwargs: object) -> None:
            pass


_log = logging.getLogger(__name__)


class HarnessLogger(BaseMembrane):
    """Structured event logger for HarnessController audit trails.

    Logs events in JSON format to both the Python logging system and,
    optionally, to a file on disk.

    Args:
        log_dir: Optional directory path to write structured log files.
        level: Python logging level (default: logging.INFO).
    """

    def __init__(self, log_dir: str | None = None, level: int = logging.INFO) -> None:
        super().__init__()
        self._level = level
        self._log_dir: Path | None = None
        self._log_file = None
        self._event_count = 0

        if log_dir:
            self._log_dir = Path(log_dir)
            self._log_dir.mkdir(parents=True, exist_ok=True)
            log_path = self._log_dir / "harness_events.jsonl"
            self._log_file = open(str(log_path), "a", encoding="utf-8")  # noqa: SIM115

    def log_event(
        self,
        event_type: str,
        source: str = "harness",
        metadata: dict | None = None,
    ) -> None:
        """Log a structured event.

        Args:
            event_type: Short identifier for the event (e.g., 'tool_called').
            source: Component that generated the event.
            metadata: Optional dict with additional context.
        """
        record = {
            "ts": time.time(),
            "event": event_type,
            "source": source,
            "meta": metadata or {},
        }
        _log.log(self._level, "[Harness] %s | %s | %s", event_type, source, metadata)
        if self._log_file:
            self._log_file.write(json.dumps(record) + "\n")
            self._log_file.flush()
        self._event_count += 1

    def log_error(self, message: str, source: str = "harness", **kwargs: object) -> None:
        """Log an error-level event."""
        self.log_event("error", source=source, metadata={"message": message, **kwargs})

    def log_warn(self, message: str, source: str = "harness", **kwargs: object) -> None:
        """Log a warning-level event."""
        self.log_event("warning", source=source, metadata={"message": message, **kwargs})

    def get_stats(self) -> dict[str, int]:
        """Return logging statistics."""
        return {"event_count": self._event_count}

    def close(self) -> None:
        """Flush and close the log file if open."""
        if self._log_file:
            self._log_file.flush()
            self._log_file.close()
            self._log_file = None

    def __del__(self) -> None:
        self.close()
