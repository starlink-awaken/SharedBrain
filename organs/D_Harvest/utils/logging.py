from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Logging ≡ Module
# 内涵 ≝ {Logging}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Logging)}
# 功能 ⊢ {Init_Logging, Execute_Logging, Validate_Logging}
# =============================================================================

# ---
# domain: D-Harvest
# layer: organ
# status: active
# ---

"""
Structured JSON logging for D-Harvest components

Provides structured JSON logging with consistent formatting and fields.
All logs include timestamp, level, component, and contextual data.
"""
import json
import logging
import sys
from datetime import UTC, datetime
from pathlib import Path
from types import TracebackType

LogContext = dict[str, object]
ExcInfoType = (
    BaseException
    | tuple[type[BaseException], BaseException, TracebackType | None]
    | bool
)

# Component identifiers for log attribution
COMPONENT = "D-Harvest"


class JSONFormatter(logging.Formatter):
    """Custom JSON formatter with consistent field ordering"""

    def format(self, record: logging.LogRecord) -> str:
        """
        Format log record as JSON

        Fields:
        - timestamp: ISO 8601 timestamp
        - level: Log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        - component: Component identifier
        - logger: Logger name
        - message: Log message
        - module: Module name
        - function: Function name
        - line: Line number
        - context: Additional contextual data (if provided)
        - exception: Exception info (if exception occurred)
        """
        log_entry = {
            "timestamp": datetime.now(UTC).isoformat(),
            "level": record.levelname,
            "component": COMPONENT,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }

        # Add context if present (via extra parameter)
        if hasattr(record, "context"):
            log_entry["context"] = record.context

        # Add exception info if present
        if record.exc_info:
            log_entry["exception"] = self.formatException(record.exc_info)

        return json.dumps(log_entry, default=str)


class HarvestLogger:
    """
    Structured logger for harvest operations

    Provides domain-specific logging methods with automatic context tracking.
    """

    def __init__(self, name: str, log_file: Path | None = None) -> None:
        """
        Initialize harvest logger

        Args:
            name: Logger name (usually module path)
            log_file: Optional file handler for output
        """
        self._logger = logging.getLogger(name)
        self._logger.setLevel(logging.DEBUG)

        # Remove existing handlers
        self._logger.handlers.clear()

        # Console handler with JSON formatter
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(JSONFormatter())
        self._logger.addHandler(console_handler)

        # Optional file handler
        if log_file:
            log_file.parent.mkdir(parents=True, exist_ok=True)
            file_handler = logging.FileHandler(log_file)
            file_handler.setLevel(logging.DEBUG)
            file_handler.setFormatter(JSONFormatter())
            self._logger.addHandler(file_handler)

    def _log_with_context(self, level: int, message: str, context: LogContext | None = None) -> None:
        """Log message with optional context"""
        extra = {"context": context} if context else {}
        self._logger.log(level, message, extra=extra)

    def debug(self, message: str, context: LogContext | None = None) -> None:
        """Log debug message"""
        self._log_with_context(logging.DEBUG, message, context)

    def info(self, message: str, context: LogContext | None = None) -> None:
        """Log info message"""
        self._log_with_context(logging.INFO, message, context)

    def warning(self, message: str, context: LogContext | None = None) -> None:
        """Log warning message"""
        self._log_with_context(logging.WARNING, message, context)

    def error(
        self,
        message: str,
        context: LogContext | None = None,
        exc_info: ExcInfoType | None = None,
    ) -> None:
        """Log error message"""
        if exc_info:
            self._logger.error(
                message, exc_info=exc_info, extra={"context": context} if context else {}
            )
        else:
            self._log_with_context(logging.ERROR, message, context)

    def critical(
        self,
        message: str,
        context: LogContext | None = None,
        exc_info: ExcInfoType | None = None,
    ) -> None:
        """Log critical message"""
        if exc_info:
            self._logger.critical(
                message, exc_info=exc_info, extra={"context": context} if context else {}
            )
        else:
            self._log_with_context(logging.CRITICAL, message, context)

    # Domain-specific logging methods

    def harvest_started(self, source_id: str, priority: str = "normal") -> None:
        """Log harvest start"""
        self.info(
            f"Harvest started for {source_id}",
            context={"source_id": source_id, "priority": priority, "event": "harvest_started"},
        )

    def harvest_completed(self, source_id: str, items_count: int, duration_ms: float) -> None:
        """Log harvest completion"""
        self.info(
            f"Harvest completed for {source_id}",
            context={
                "source_id": source_id,
                "items_count": items_count,
                "duration_ms": duration_ms,
                "event": "harvest_completed",
            },
        )

    def harvest_failed(self, source_id: str, error: str, error_type: str) -> None:
        """Log harvest failure"""
        self.error(
            f"Harvest failed for {source_id}: {error}",
            context={"source_id": source_id, "error_type": error_type, "event": "harvest_failed"},
        )

    def checkpoint_saved(self, source_id: str, step: str) -> None:
        """Log checkpoint save"""
        self.debug(
            f"Checkpoint saved for {source_id} at {step}",
            context={"source_id": source_id, "step": step, "event": "checkpoint_saved"},
        )

    def quality_gate_rejected(self, source_id: str, score: float, reason: str) -> None:
        """Log quality gate rejection"""
        self.warning(
            f"Quality gate rejected {source_id}",
            context={
                "source_id": source_id,
                "score": score,
                "reason": reason,
                "event": "quality_rejected",
            },
        )

    def source_locked(self, source_id: str, holder_id: str) -> None:
        """Log source lock acquisition"""
        self.debug(
            f"Source locked: {source_id} by {holder_id}",
            context={"source_id": source_id, "holder_id": holder_id, "event": "source_locked"},
        )

    def rate_limit_exceeded(self, source_id: str, retry_after: int | None = None) -> None:
        """Log rate limit exceeded"""
        self.warning(
            f"Rate limit exceeded for {source_id}",
            context={"source_id": source_id, "retry_after": retry_after, "event": "rate_limited"},
        )


def get_logger(name: str, log_file: Path | None = None) -> HarvestLogger:
    """
    Get or create a structured logger for a module

    Args:
        name: Logger name (usually __name__)
        log_file: Optional file for log output

    Returns:
        HarvestLogger instance
    """
    return HarvestLogger(name, log_file)
