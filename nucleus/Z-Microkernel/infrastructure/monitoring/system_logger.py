"""
---
Type: Core Component
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
Layer: L0
Constraint: "[!!] STRUCTURED_LOGGING_WITH_JSON_FORMAT"
Summary: 'SystemLogger — The structured logging system of the microkernel'
Tags:
- logging
- structured
- json
- observability
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# System Logger ≡ Module
# 内涵 ≝ {System, Logger}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, SystemLogger)}
# 功能 ⊢ {System_Logger, Init_System, Validate_Logger}
# =============================================================================
# 📝 SystemLogger - The structured logging system
# Purpose: Provide structured JSON logging for the microkernel
import json
import logging
import os
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

_log = logging.getLogger(__name__)
if "BOS_ROOT" in os.environ:
    pass

# Import Interface
if "BOS_ROOT" in os.environ:
    _bos_root = os.environ.get("BOS_ROOT", "")
    if _bos_root:
        sys.path.insert(0, _bos_root)
else:
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../../")))

from nucleus.interfaces import IOrgan

_log = logging.getLogger(__name__)


class StructuredLogFormatter(logging.Formatter):
    """
    JSON format structured log formatter
    """

    def __init__(self, indent: int | None = None, default_extra: dict[str, Any] | None = None):
        """
        Initialize formatter

        Args:
            indent: JSON indentation (None for compact format)
            default_extra: Default extra fields to add to each log record
        """
        super().__init__()
        self.indent = indent
        self.default_extra = default_extra or {}

    def format(self, record: logging.LogRecord) -> str:
        """
        Format log record as JSON string

        Args:
            record: Log record object

        Returns:
            JSON formatted log string
        """
        # Basic log structure
        log_data = {
            "timestamp": self._format_timestamp(record.created),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "source": {
                "file": record.pathname,
                "line": record.lineno,
                "function": record.funcName,
            },
        }

        # Add exception info if available
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)

        # Add stack info if available
        if record.stack_info:
            log_data["stack"] = record.stack_info

        # Merge default extra fields
        extra_data = dict(self.default_extra)

        # Extract extra fields from record (non-standard attributes)
        standard_attrs = {
            "name",
            "msg",
            "args",
            "levelname",
            "levelno",
            "pathname",
            "filename",
            "module",
            "exc_info",
            "exc_text",
            "stack_info",
            "lineno",
            "funcName",
            "created",
            "msecs",
            "relativeCreated",
            "thread",
            "threadName",
            "processName",
            "process",
            "getMessage",
        }

        for attr, value in record.__dict__.items():
            if attr not in standard_attrs and not attr.startswith("_"):
                extra_data[attr] = value

        # Add extra fields if available
        if extra_data:
            log_data["extra"] = extra_data

        # Output JSON
        return json.dumps(log_data, ensure_ascii=False, indent=self.indent, default=str)

    def _format_timestamp(self, timestamp: float) -> str:
        """Format timestamp in ISO 8601 format"""
        dt = datetime.fromtimestamp(timestamp, tz=UTC)
        return dt.isoformat()


class SystemLogger(IOrgan):
    """
    The structured logging system of the microkernel

    Provides structured JSON logging with custom event methods
    """

    def __init__(
        self,
        name: str = "system",
        level: int = logging.INFO,
        handler: logging.Handler | None = None,
        default_extra: dict[str, Any] | None = None,
    ):
        """
        Initialize System Logger

        Args:
            name: Logger name
            level: Logging level
            handler: Custom log handler (uses StreamHandler if None)
            default_extra: Default extra fields for all logs
        """
        self.metadata_path = "nucleus/Z-Microkernel/core/system_logger.py"
        self.organ_name = "SystemLogger"
        self.organ_id = f"SL-{id(self):x}"
        self.status = "INITIALIZING"

        self.logger = logging.getLogger(name)
        self.logger.setLevel(level)
        self.logger.handlers = []  # Clear existing handlers

        # Create handler
        if handler is None:
            handler = logging.StreamHandler(sys.stdout)

        # Set formatter
        formatter = StructuredLogFormatter(default_extra=default_extra)
        handler.setFormatter(formatter)
        self.logger.addHandler(handler)

        # Prevent propagation
        self.logger.propagate = False

        self.name = name
        self.default_extra = default_extra or {}

        # Initialize
        self.initialize()

    def initialize(self) -> None:
        """Initialize the logger."""
        self.status = "ACTIVE"
        _log.info("[SystemLogger] {self.organ_id} initialized")

    def shutdown(self) -> None:
        """Shutdown the logger."""
        self.status = "SHUTDOWN"
        _log.info("[SystemLogger] {self.organ_id} shutdown")

    def _log_with_extra(
        self,
        level: int,
        message: str,
        event_type: str,
        extra: dict[str, Any] | None = None,
        **kwargs,
    ) -> None:
        """
        Internal method: Log with extra fields

        Args:
            level: Logging level
            message: Log message
            event_type: Event type identifier
            extra: Extra fields dict
            **kwargs: Additional keyword args as extra fields
        """
        # Merge extra fields
        merged_extra = dict(self.default_extra)
        merged_extra["event_type"] = event_type
        if extra:
            merged_extra.update(extra)
        merged_extra.update(kwargs)

        # Create and log LogRecord
        self.logger.log(level, message, extra=merged_extra)

    def debug(self, message: str, extra: dict[str, Any] | None = None, **kwargs) -> None:
        """Log DEBUG level message"""
        self._log_with_extra(logging.DEBUG, message, "generic", extra, **kwargs)

    def info(self, message: str, extra: dict[str, Any] | None = None, **kwargs) -> None:
        """Log INFO level message"""
        self._log_with_extra(logging.INFO, message, "generic", extra, **kwargs)

    def warning(self, message: str, extra: dict[str, Any] | None = None, **kwargs) -> None:
        """Log WARNING level message"""
        self._log_with_extra(logging.WARNING, message, "generic", extra, **kwargs)

    def error(
        self, message: str, exc_info: bool = False, extra: dict[str, Any] | None = None, **kwargs
    ) -> None:
        """Log ERROR level message"""
        if exc_info:
            self.logger.exception(message, extra={**(extra or {}), **kwargs})
        else:
            self._log_with_extra(logging.ERROR, message, "generic", extra, **kwargs)

    def critical(self, message: str, extra: dict[str, Any] | None = None, **kwargs) -> None:
        """Log CRITICAL level message"""
        self._log_with_extra(logging.CRITICAL, message, "generic", extra, **kwargs)


def get_system_logger(
    name: str = "system",
    level: int = logging.INFO,
    output_file: str | Path | None = None,
    default_extra: dict[str, Any] | None = None,
) -> SystemLogger:
    """
    Get a configured SystemLogger instance

    Args:
        name: Logger name
        level: Logging level
        output_file: Output file path (None for stdout)
        default_extra: Default extra fields

    Returns:
        Configured SystemLogger instance
    """
    handler: logging.Handler

    if output_file:
        handler = logging.FileHandler(output_file)
    else:
        handler = logging.StreamHandler(sys.stdout)

    return SystemLogger(name=name, level=level, handler=handler, default_extra=default_extra)
