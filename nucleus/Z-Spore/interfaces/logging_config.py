"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-GN01-01_differentiation_protocol.md
Layer: L3
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Logging Config ≡ Module
# 内涵 ≝ {Logging, Config}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, LoggingConfig)}
# 功能 ⊢ {Logging_Config, Init_Logging, Validate_Config}
# =============================================================================

"""
B-OS 结构化日志系统 — Agent 可读性优先 (ADR-015)

核心设计原则:
- 所有日志输出 JSON Lines 格式（Agent 可直接解析）
- 每条日志携带 context 字段：intent_id, task_id, worker_id, component
- 支持 LogQL/PromQL 查询（配合 M3 可观测性栈）
- 兼容现有 print() 调用（提供 bos_print 替代）

---
Type: Interface
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: Z-Microkernel
Summary: B-OS structured JSON logging system with ContextVar injection (M1.14)
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""


import json
import logging
import logging.handlers
import os
import sys
from collections.abc import Generator
from contextlib import contextmanager
from contextvars import ContextVar
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

# ---------------------------------------------------------------------------
# ContextVar definitions — thread/coroutine safe context storage
# ---------------------------------------------------------------------------

_ctx_intent_id: ContextVar[str] = ContextVar("intent_id", default="")
_ctx_task_id: ContextVar[str] = ContextVar("task_id", default="")
_ctx_worker_id: ContextVar[str] = ContextVar("worker_id", default="")
_ctx_session_id: ContextVar[str] = ContextVar("session_id", default="")

# ---------------------------------------------------------------------------
# BOSContextFilter — injects ContextVar values into every LogRecord
# ---------------------------------------------------------------------------


class BOSContextFilter(logging.Filter):
    """Inject distributed-tracing context into every LogRecord.

    Reads from the four module-level ContextVar instances so that async
    tasks and threads each carry their own isolated context values.
    """

    def filter(self, record: logging.LogRecord) -> bool:
        record.intent_id = _ctx_intent_id.get()
        record.task_id = _ctx_task_id.get()
        record.worker_id = _ctx_worker_id.get()
        record.session_id = _ctx_session_id.get()
        return True


# ---------------------------------------------------------------------------
# BOSJsonFormatter — renders LogRecord as a single JSON Lines object
# ---------------------------------------------------------------------------


class BOSJsonFormatter(logging.Formatter):
    """Format log records as JSON Lines (one JSON object per line).

    Every record contains:
    - timestamp  : ISO-8601 with milliseconds and UTC "Z" suffix
    - level      : DEBUG / INFO / WARNING / ERROR / CRITICAL
    - message    : the formatted log message
    - component  : the B-OS component name passed to setup_logging / get_logger
    - logger     : the Python logger name (e.g. "bos.execution")
    - intent_id  : from ContextVar (may be empty string)
    - task_id    : from ContextVar
    - worker_id  : from ContextVar
    - session_id : from ContextVar
    - exc_info   : traceback string when an exception is attached (optional)
    - extra      : dict of any additional fields added via the `extra` kwarg
    """

    RESERVED_ATTRS: frozenset[str] = frozenset(
        {
            "name",
            "msg",
            "args",
            "created",
            "filename",
            "funcName",
            "levelname",
            "levelno",
            "lineno",
            "module",
            "msecs",
            "message",
            "pathname",
            "process",
            "processName",
            "relativeCreated",
            "stack_info",
            "thread",
            "threadName",
            "exc_info",
            "exc_text",
            # Python 3.12+ asyncio task name
            "taskName",
            # injected by BOSContextFilter
            "intent_id",
            "task_id",
            "worker_id",
            "session_id",
            # injected by BOSJsonFormatter itself
            "component",
        }
    )

    # Fields whose values must be redacted before logging (PII / secrets)
    SENSITIVE_FIELDS: frozenset[str] = frozenset(
        {
            "password",
            "passwd",
            "token",
            "api_key",
            "apikey",
            "api_secret",
            "secret",
            "access_token",
            "refresh_token",
            "bearer",
            "authorization",
            "private_key",
            "privatekey",
            "ssn",
            "social_security",
            "credit_card",
            "card_number",
            "cvv",
            "pin",
        }
    )

    def __init__(self, component: str = "system") -> None:
        super().__init__()
        self.component = component

    def _redact_value(self, key: str, value: Any) -> Any:
        """Return '***REDACTED***' when key is a known sensitive field."""
        if key.lower() in {k.lower() for k in self.SENSITIVE_FIELDS}:
            return "***REDACTED***"
        return value

    def format(self, record: logging.LogRecord) -> str:
        # Build timestamp in ISO-8601 / UTC with milliseconds
        ts = datetime.fromtimestamp(record.created, tz=UTC)
        timestamp = ts.strftime("%Y-%m-%dT%H:%M:%S.") + f"{ts.microsecond // 1000:03d}Z"

        payload: dict[str, Any] = {
            "schema_version": "1.0",
            "timestamp": timestamp,
            "level": record.levelname,
            "message": record.getMessage(),
            "component": self.component,
            "logger": record.name,
            "intent_id": getattr(record, "intent_id", ""),
            "task_id": getattr(record, "task_id", ""),
            "worker_id": getattr(record, "worker_id", ""),
            "session_id": getattr(record, "session_id", ""),
        }

        # Optional: exception info
        if record.exc_info:
            payload["exc_info"] = self.formatException(record.exc_info)
        elif record.exc_text:
            payload["exc_info"] = record.exc_text

        # Optional: extra fields (anything beyond the standard LogRecord attrs)
        extra: dict[str, Any] = {}
        for key, value in record.__dict__.items():
            if key not in self.RESERVED_ATTRS and not key.startswith("_"):
                value = self._redact_value(key, value)
                # Skip non-serialisable objects silently
                try:
                    json.dumps(value)
                    extra[key] = value
                except (TypeError, ValueError):
                    extra[key] = str(value)

        if extra:
            payload["extra"] = extra

        return json.dumps(payload, ensure_ascii=False)


# ---------------------------------------------------------------------------
# Human-readable formatter (dev mode)
# ---------------------------------------------------------------------------

_LEVEL_COLORS = {
    "DEBUG": "\033[36m",  # cyan
    "INFO": "\033[32m",  # green
    "WARNING": "\033[33m",  # yellow
    "ERROR": "\033[31m",  # red
    "CRITICAL": "\033[35m",  # magenta
}
_RESET = "\033[0m"

_LEVEL_EMOJI = {
    "DEBUG": "🔍",
    "INFO": "ℹ️ ",
    "WARNING": "⚠️ ",
    "ERROR": "❌",
    "CRITICAL": "🔥",
}


class BOSHumanFormatter(logging.Formatter):
    """Human-readable, colorised formatter for development mode."""

    def __init__(self, component: str = "system") -> None:
        super().__init__()
        self.component = component
        self._use_color = sys.stderr.isatty()

    def format(self, record: logging.LogRecord) -> str:
        ts = datetime.fromtimestamp(record.created, tz=UTC).strftime("%H:%M:%S.%f")[:-3]

        level = record.levelname
        emoji = _LEVEL_EMOJI.get(level, "  ")
        color = _LEVEL_COLORS.get(level, "") if self._use_color else ""
        reset = _RESET if self._use_color else ""

        ctx_parts = []
        for attr in ("task_id", "worker_id", "session_id", "intent_id"):
            val = getattr(record, attr, "")
            if val:
                ctx_parts.append(f"{attr}={val}")
        ctx_str = f" [{', '.join(ctx_parts)}]" if ctx_parts else ""

        line = (
            f"{color}{emoji} {ts} [{level:8s}] "
            f"[{self.component}] {record.getMessage()}{ctx_str}{reset}"
        )

        if record.exc_info:
            line += "\n" + self.formatException(record.exc_info)

        return line


# ---------------------------------------------------------------------------
# Context management API
# ---------------------------------------------------------------------------


@contextmanager
def log_context(
    intent_id: str = "",
    task_id: str = "",
    worker_id: str = "",
    session_id: str = "",
) -> Generator[None]:
    """Set log context fields for the duration of the ``with`` block.

    Thread and coroutine-safe thanks to :mod:`contextvars`.

    Example::

        with log_context(task_id="task-abc", worker_id="wk-001"):
            logger.info("Worker started")
    """
    tokens = [
        _ctx_intent_id.set(intent_id),
        _ctx_task_id.set(task_id),
        _ctx_worker_id.set(worker_id),
        _ctx_session_id.set(session_id),
    ]
    try:
        yield
    finally:
        _ctx_intent_id.reset(tokens[0])
        _ctx_task_id.reset(tokens[1])
        _ctx_worker_id.reset(tokens[2])
        _ctx_session_id.reset(tokens[3])


# ---------------------------------------------------------------------------
# setup_logging — configure handlers for a component
# ---------------------------------------------------------------------------

# Keep track of loggers we've already configured so repeated calls are safe
_configured_loggers: set[str] = set()

# Project root (two levels up from this file: nucleus/interfaces/ → project root)
_PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent


def setup_logging(
    component: str,
    level: str = "INFO",
    json_output: bool = True,
) -> logging.Logger:
    """Configure and return the B-OS logger for *component*.

    Parameters
    ----------
    component:
        Short component name, e.g. ``"D-Execution"``.  Will be embedded in
        every log line and used to derive the logger name ``bos.<component>``.
    level:
        Minimum log level string (``"DEBUG"``, ``"INFO"``, …).
    json_output:
        When ``True`` (default / production mode) emit JSON Lines.
        When ``False`` (dev mode) emit human-readable colorised output.
        The ``BOS_LOG_FORMAT`` environment variable overrides this flag:
        set it to ``"human"`` to force human-readable output regardless.

    Returns
    -------
    logging.Logger
    """
    env_format = os.environ.get("BOS_LOG_FORMAT", "").lower()
    if env_format == "human":
        json_output = False
    elif env_format == "json":
        json_output = True

    logger_name = f"bos.{component}"
    logger = logging.getLogger(logger_name)

    # Idempotent — don't double-add handlers
    if logger_name in _configured_loggers:
        return logger

    numeric_level = getattr(logging, level.upper(), logging.INFO)
    logger.setLevel(numeric_level)
    logger.propagate = False

    context_filter = BOSContextFilter()

    # --- stderr handler ---
    stderr_handler = logging.StreamHandler(sys.stderr)
    stderr_handler.setLevel(numeric_level)
    stderr_handler.addFilter(context_filter)
    if json_output:
        stderr_handler.setFormatter(BOSJsonFormatter(component=component))
    else:
        stderr_handler.setFormatter(BOSHumanFormatter(component=component))
    logger.addHandler(stderr_handler)

    # --- file handler (JSON Lines) ---
    # BOS_LOG_DIR env var allows K8s PVC mounts to override the default path (OPS-04)
    log_dir = Path(os.environ.get("BOS_LOG_DIR", str(_PROJECT_ROOT / "logs")))
    try:
        log_dir.mkdir(parents=True, exist_ok=True)
        safe_component = component.replace("/", "_").replace(" ", "_")
        log_file = log_dir / f"bos_{safe_component}.jsonl"
        file_handler = logging.handlers.RotatingFileHandler(
            log_file,
            maxBytes=10 * 1024 * 1024,  # 10 MiB
            backupCount=5,
            encoding="utf-8",
        )
        file_handler.setLevel(numeric_level)
        file_handler.addFilter(context_filter)
        # File always uses JSON Lines regardless of json_output flag
        file_handler.setFormatter(BOSJsonFormatter(component=component))
        logger.addHandler(file_handler)
    except OSError:
        # Gracefully degrade when analysis/analysis/logs/ is not writable (e.g. in some CI envs)
        pass

    _configured_loggers.add(logger_name)
    return logger


# ---------------------------------------------------------------------------
# get_logger — lightweight accessor for pre-configured loggers
# ---------------------------------------------------------------------------


def get_logger(component: str) -> logging.Logger:
    """Return the ``bos.<component>`` logger, configuring it on first access.

    This is the primary entry point for other modules::

        from .logging_config import get_logger
        logger = get_logger("D-Execution")
        logger.info("Worker started")
    """
    logger_name = f"bos.{component}"
    if logger_name not in _configured_loggers:
        setup_logging(component)
    return logging.getLogger(logger_name)


# ---------------------------------------------------------------------------
# bos_print — structured replacement for print()
# ---------------------------------------------------------------------------


def bos_print(
    message: str,
    component: str = "system",
    level: str = "INFO",
    **extra: Any,
) -> None:
    """Structured replacement for ``print()`` calls.

    In JSON mode:   emits a full JSON Lines record via the component logger.
    In human mode:  prints a colourised, emoji-prefixed line to stdout.

    Parameters
    ----------
    message:
        The text to log.
    component:
        The originating component name.
    level:
        Log level string (default ``"INFO"``).
    **extra:
        Additional key=value fields embedded in the log record.
    """
    logger = get_logger(component)
    numeric_level = getattr(logging, level.upper(), logging.INFO)
    logger.log(numeric_level, message, extra=extra if extra else None)
