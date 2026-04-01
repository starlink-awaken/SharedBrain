import logging
from pathlib import Path
from typing import Any

from _typeshed import Incomplete

from nucleus.Z_Spore.interfaces import IOrgan as IOrgan

class StructuredLogFormatter(logging.Formatter):
    indent: Incomplete
    default_extra: Incomplete
    def __init__(
        self, indent: int | None = None, default_extra: dict[str, Any] | None = None
    ) -> None: ...
    def format(self, record: logging.LogRecord) -> str: ...

class SystemLogger(IOrgan):
    metadata_path: str
    organ_name: str
    organ_id: Incomplete
    status: str
    logger: Incomplete
    name: Incomplete
    default_extra: Incomplete
    def __init__(
        self,
        name: str = "system",
        level: int = ...,
        handler: logging.Handler | None = None,
        default_extra: dict[str, Any] | None = None,
    ) -> None: ...
    def initialize(self) -> None: ...
    def shutdown(self) -> None: ...
    def debug(self, message: str, extra: dict[str, Any] | None = None, **kwargs) -> None: ...
    def info(self, message: str, extra: dict[str, Any] | None = None, **kwargs) -> None: ...
    def warning(self, message: str, extra: dict[str, Any] | None = None, **kwargs) -> None: ...
    def error(
        self, message: str, exc_info: bool = False, extra: dict[str, Any] | None = None, **kwargs
    ) -> None: ...
    def critical(self, message: str, extra: dict[str, Any] | None = None, **kwargs) -> None: ...

def get_system_logger(
    name: str = "system",
    level: int = ...,
    output_file: str | Path | None = None,
    default_extra: dict[str, Any] | None = None,
) -> SystemLogger: ...
