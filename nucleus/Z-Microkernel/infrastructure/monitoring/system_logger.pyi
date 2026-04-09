import logging
from pathlib import Path
from typing import Any

from nucleus.Z_Spore.interfaces import IOrgan as IOrgan

class StructuredLogFormatter(logging.Formatter):
    indent: int | None
    default_extra: dict[str, Any]
    def __init__(
        self, indent: int | None = None, default_extra: dict[str, Any] | None = None
    ) -> None: ...
    def format(self, record: logging.LogRecord) -> str: ...
    def _format_timestamp(self, timestamp: float) -> str: ...

class SystemLogger(IOrgan):
    metadata_path: str
    organ_name: str
    organ_id: str
    status: str
    logger: logging.Logger
    name: str
    default_extra: dict[str, Any]
    def __init__(
        self,
        name: str = "system",
        level: int | str = ...,
        handler: logging.Handler | None = None,
        default_extra: dict[str, Any] | None = None,
        output_file: str | Path | None = None,
        max_bytes: int = ...,
        backup_count: int = ...,
    ) -> None: ...
    def initialize(self) -> None: ...
    def shutdown(self) -> None: ...
    def _log_with_extra(
        self,
        level: int,
        message: str,
        event_type: str,
        extra: dict[str, Any] | None = None,
        **kwargs: Any,
    ) -> None: ...
    def debug(self, message: str, extra: dict[str, Any] | None = None, **kwargs: Any) -> None: ...
    def info(self, message: str, extra: dict[str, Any] | None = None, **kwargs: Any) -> None: ...
    def warning(self, message: str, extra: dict[str, Any] | None = None, **kwargs: Any) -> None: ...
    def error(
        self,
        message: str,
        exc_info: bool = False,
        extra: dict[str, Any] | None = None,
        **kwargs: Any,
    ) -> None: ...
    def critical(self, message: str, extra: dict[str, Any] | None = None, **kwargs: Any) -> None: ...

def get_system_logger(
    name: str = "system",
    level: int | str = ...,
    output_file: str | Path | None = None,
    default_extra: dict[str, Any] | None = None,
    max_bytes: int = ...,
    backup_count: int = ...,
) -> SystemLogger: ...
