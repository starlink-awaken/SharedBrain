from __future__ import annotations

"""
---
Type: Module
Layer: L1
Domain: Z-Microkernel
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Summary: 'Logging configuration and utilities for B-OS.'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Logging Config ≡ Module
# 内涵 ≝ {Logging, Config}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, LoggingConfig)}
# 功能 ⊢ {Logging_Config, Init_Logging, Validate_Config}
# =============================================================================



import logging
import os
import sys
from pathlib import Path


class LoggingConfig:
    """Centralized logging configuration.

    Provides unified logging setup with structured formatting
    and configurable levels per component.
    """

    # Environment variables
    ENV_LOG_LEVEL = "BOS_LOG_LEVEL"
    ENV_LOG_FILE = "BOS_LOG_FILE"
    ENV_LOG_FORMAT = "BOS_LOG_FORMAT"

    # Default paths
    DEFAULT_LOG_DIR = "logs"
    DEFAULT_LOG_FILE = "bos.log"

    # Log levels
    LEVELS = {
        "DEBUG": logging.DEBUG,
        "INFO": logging.INFO,
        "WARNING": logging.WARNING,
        "ERROR": logging.ERROR,
        "CRITICAL": logging.CRITICAL,
    }

    # Format templates
    FORMAT_SIMPLE = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    FORMAT_DETAILED = (
        "%(asctime)s | %(levelname)-8s | %(name)s:%(funcName)s:%(lineno)d | %(message)s"
    )
    FORMAT_STRUCTURED = (
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s | "
        "{\"timestamp\":\"%(asctime)s\",\"level\":\"%(levelname)s\",\"logger\":\"%(name)s\","
        "\"function\":\"%(funcName)s\",\"line\":%(lineno)d,\"message\":\"%(message)s\"}"
    )

    @classmethod
    def get_log_level(cls) -> int:
        """Get configured log level from environment."""
        level_name = os.environ.get(cls.ENV_LOG_LEVEL, "INFO")
        return cls.LEVELS.get(level_name.upper(), logging.INFO)

    @classmethod
    def get_log_file(cls) -> str | None:
        """Get log file path from environment."""
        log_file = os.environ.get(cls.ENV_LOG_FILE)
        if log_file:
            return log_file

        # Default log file in BOS_ROOT/logs
        bos_root = Path.home() / ".bos"
        if "BOS_ROOT" in os.environ:
            bos_root = Path(os.environ["BOS_ROOT"])

        log_dir = bos_root / cls.DEFAULT_LOG_DIR
        log_dir.mkdir(parents=True, exist_ok=True)
        return str(log_dir / cls.DEFAULT_LOG_FILE)

    @classmethod
    def get_formatter(cls) -> logging.Formatter:
        """Get log formatter based on configuration."""
        format_str = os.environ.get(cls.ENV_LOG_FORMAT, cls.FORMAT_DETAILED)
        return logging.Formatter(format_str)

    @classmethod
    def setup_logging(cls, logger_name: str | None = None) -> logging.Logger:
        """Setup logging for a component.

        Args:
            logger_name: Logger name (uses __name__ if None)

        Returns:
            Configured logger instance
        """
        if logger_name is None:
            logger_name = "bos"

        logger = logging.getLogger(logger_name)

        # Prevent duplicate handlers
        if logger.handlers:
            return logger

        # Set level
        logger.setLevel(cls.get_log_level())

        # Console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(cls.get_log_level())
        console_handler.setFormatter(cls.get_formatter())
        logger.addHandler(console_handler)

        # File handler (if configured)
        log_file = cls.get_log_file()
        if log_file and log_file != "stdout":
            file_handler = logging.FileHandler(log_file)
            file_handler.setLevel(cls.get_log_level())
            file_handler.setFormatter(cls.get_formatter())
            logger.addHandler(file_handler)

        return logger


class ComponentLogger:
    """Logger wrapper for B-OS components.

    Provides consistent logging interface with component context.
    """

    def __init__(self, component: str, logger: logging.Logger | None = None) -> None:
        """Initialize component logger.

        Args:
            component: Component name (e.g., "StateMgmt", "DHTRouter")
            logger: Optional existing logger
        """
        self.component = component
        self._logger = logger or logging.getLogger(f"bos.{component}")

    def _format_message(self, message: str) -> str:
        """Format message with component prefix."""
        return f"[{self.component}] {message}"

    def debug(self, message: str, **kwargs: object) -> None:
        """Log debug message."""
        self._logger.debug(self._format_message(message), **kwargs)

    def info(self, message: str, **kwargs: object) -> None:
        """Log info message."""
        self._logger.info(self._format_message(message), **kwargs)

    def warning(self, message: str, **kwargs: object) -> None:
        """Log warning message."""
        self._logger.warning(self._format_message(message), **kwargs)

    def error(self, message: str, **kwargs: object) -> None:
        """Log error message."""
        self._logger.error(self._format_message(message), **kwargs)

    def critical(self, message: str, **kwargs: object) -> None:
        """Log critical message."""
        self._logger.critical(self._format_message(message), **kwargs)

    def exception(self, message: str, **kwargs: object) -> None:
        """Log exception with stack trace."""
        self._logger.exception(self._format_message(message), **kwargs)


# Re-export
__all__ = [
    "LoggingConfig",
    "ComponentLogger",
]
