import logging
import types
from pathlib import Path
from typing import Any

from _typeshed import Incomplete

__all__ = ["StructuredLogFormatter", "HarnessLogger", "get_harness_logger"]

class StructuredLogFormatter(logging.Formatter):
    indent: Incomplete
    default_extra: dict[str, Any]
    def __init__(
        self, indent: int | None = None, default_extra: dict[str, Any] | None = None
    ) -> None: ...
    def format(self, record: logging.LogRecord) -> str: ...
    def _format_timestamp(self, timestamp: float) -> str: ...

class HarnessLogger:
    logger: logging.Logger
    name: str
    default_extra: dict[str, Any]
    def __init__(
        self,
        name: str = "harness",
        level: int = ...,
        handler: logging.Handler | None = None,
        default_extra: dict[str, Any] | None = None,
    ) -> None: ...
    def _log_with_extra(
        self,
        level: int,
        message: str,
        event_type: str,
        extra: dict[str, Any] | None = None,
        **kwargs: Any,
    ) -> None: ...
    def reshape_event(
        self,
        status: str,
        strategy: str | None = None,
        source_type: str | None = None,
        tokens_saved: int | None = None,
        duration_ms: float | None = None,
        input_tokens: int | None = None,
        output_tokens: int | None = None,
        extra: dict[str, Any] | None = None,
        level: int = ...,
    ) -> None: ...
    def snapshot_event(
        self,
        action: str,
        snapshot_id: str | None = None,
        storage_type: str | None = None,
        size_bytes: int | None = None,
        duration_ms: float | None = None,
        parent_snapshot: str | None = None,
        metadata: dict[str, Any] | None = None,
        extra: dict[str, Any] | None = None,
        level: int = ...,
    ) -> None: ...
    def rollback_event(
        self,
        status: str,
        trigger: str | None = None,
        agent_id: str | None = None,
        from_snapshot: str | None = None,
        to_snapshot: str | None = None,
        affected_components: list[Any] | None = None,
        duration_ms: float | None = None,
        reason: str | None = None,
        extra: dict[str, Any] | None = None,
        level: int = ...,
    ) -> None: ...
    def arena_event(
        self,
        status: str,
        test_id: str | None = None,
        test_type: str | None = None,
        agent_count: int | None = None,
        duration_ms: float | None = None,
        passed: bool | None = None,
        failures: list[Any] | None = None,
        extra: dict[str, Any] | None = None,
        level: int = ...,
    ) -> None: ...
    def debug(
        self, message: str, extra: dict[str, Any] | None = None, **kwargs: Any
    ) -> None: ...
    def info(
        self, message: str, extra: dict[str, Any] | None = None, **kwargs: Any
    ) -> None: ...
    def warning(
        self, message: str, extra: dict[str, Any] | None = None, **kwargs: Any
    ) -> None: ...
    def error(
        self,
        message: str,
        exc_info: bool = False,
        extra: dict[str, Any] | None = None,
        **kwargs: Any,
    ) -> None: ...
    def critical(
        self, message: str, extra: dict[str, Any] | None = None, **kwargs: Any
    ) -> None: ...
    def log_event(
        self, event_type: str, source: str, metadata: dict[str, Any] | None = None, level: int = ...
    ) -> None: ...
    def operation_context(
        self,
        operation_name: str,
        event_type: str = "operation",
        extra: dict[str, Any] | None = None,
        log_start: bool = True,
        log_end: bool = True,
    ) -> _OperationContext: ...

class _OperationContext:
    logger: HarnessLogger
    operation_name: str
    event_type: str
    extra: dict[str, Any]
    log_start: bool
    log_end: bool
    start_time: float | None
    def __init__(
        self,
        logger: HarnessLogger,
        operation_name: str,
        event_type: str,
        extra: dict[str, Any] | None,
        log_start: bool,
        log_end: bool,
    ) -> None: ...
    def __enter__(self) -> _OperationContext: ...
    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: types.TracebackType | None,
    ) -> None: ...

def get_harness_logger(
    name: str = "harness",
    level: int = ...,
    output_file: str | Path | None = None,
    default_extra: dict[str, Any] | None = None,
) -> HarnessLogger: ...
