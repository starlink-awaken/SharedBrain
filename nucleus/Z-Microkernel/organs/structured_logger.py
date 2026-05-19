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
# Structured Logger ≡ Module
# 内涵 ≝ {Structured, Logger}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, StructuredLogger)}
# 功能 ⊢ {Structured_Logger, Init_Structured, Validate_Logger}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: microkernel
# status: active
# ---

import json
import re
from collections import deque
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

_MAX_BUFFER = 10_000


@dataclass
class LogEntry:
    timestamp: str
    level: str
    message: str
    domain: str
    trace_id: str | None = None
    span_id: str | None = None
    extra: dict = field(default_factory=dict)

    def to_observability_envelope(self) -> dict[str, Any]:
        """Normalize log entry semantics for troubleshooting workflows."""

        status_map = {
            "ERROR": ("error", "error"),
            "WARNING": ("degraded", "warning"),
            "INFO": ("ok", "info"),
            "DEBUG": ("ok", "info"),
        }
        status, severity = status_map.get(self.level, ("ok", "info"))
        failure: dict[str, str] | None = None
        if self.level == "ERROR":
            failure = {"type": "LogError", "message": self.message}

        return {
            "envelope_version": "1.0",
            "signal": "log",
            "component": self.domain,
            "status": status,
            "severity": severity,
            "message": self.message,
            "timestamp": self.timestamp,
            "failure": failure,
            "context": {
                "level": self.level,
                "trace_id": self.trace_id,
                "span_id": self.span_id,
                **self.extra,
            },
        }


class StructuredLogger(BaseMembrane):
    """Domain-scoped structured logger with in-memory ring buffer."""

    def __init__(self, domain: str) -> None:
        super().__init__(metadata_path=__file__)
        self.domain = domain
        self._buffer: deque[LogEntry] = deque(maxlen=_MAX_BUFFER)
        self._trace_id: str | None = None
        self._span_id: str | None = None

    # -- BaseMembrane abstract methods --

    def initialize(self) -> None:
        self.status = "RUNNING"

    def shutdown(self) -> None:
        self._buffer.clear()
        self.status = "STOPPED"

    def validate_access(self, operation: str, context: dict[str, Any]) -> bool:
        return True

    def get_metadata(self) -> dict[str, Any]:
        return {"organ": "StructuredLogger", "domain": self.domain}

    def get_registry_info(self) -> dict[str, Any]:
        return {"name": "structured_logger", "version": "1.0.0"}

    # -- Internal --

    def _emit(self, level: str, msg: str, **kwargs: Any) -> LogEntry:
        entry = LogEntry(
            timestamp=datetime.now(UTC).isoformat(),
            level=level,
            message=msg,
            domain=self.domain,
            trace_id=self._trace_id,
            span_id=self._span_id,
            extra=kwargs,
        )
        self._buffer.append(entry)
        return entry

    # -- Public API --

    def info(self, msg: str, **kwargs: Any) -> LogEntry:
        return self._emit("INFO", msg, **kwargs)

    def warning(self, msg: str, **kwargs: Any) -> LogEntry:
        return self._emit("WARNING", msg, **kwargs)

    def error(self, msg: str, **kwargs: Any) -> LogEntry:
        return self._emit("ERROR", msg, **kwargs)

    def debug(self, msg: str, **kwargs: Any) -> LogEntry:
        return self._emit("DEBUG", msg, **kwargs)

    def with_trace(self, trace_id: str, span_id: str) -> StructuredLogger:
        clone = StructuredLogger(self.domain)
        clone._buffer = self._buffer  # shared buffer
        clone._trace_id = trace_id
        clone._span_id = span_id
        return clone

    def get_recent(self, count: int = 100) -> list[LogEntry]:
        items = list(self._buffer)
        return items[-count:]

    def search(self, pattern: str, level: str | None = None) -> list[LogEntry]:
        regex = re.compile(pattern)
        results: list[LogEntry] = []
        for entry in self._buffer:
            if level and entry.level != level:
                continue
            if regex.search(entry.message):
                results.append(entry)
        return results

    @staticmethod
    def to_json(entry: LogEntry) -> str:
        return json.dumps(
            {
                "timestamp": entry.timestamp,
                "level": entry.level,
                "message": entry.message,
                "domain": entry.domain,
                "trace_id": entry.trace_id,
                "span_id": entry.span_id,
                "extra": entry.extra,
                "observability": entry.to_observability_envelope(),
            }
        )
