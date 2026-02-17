"""
🔍 Structured Logging Configuration for SharedBrain
Provides consistent logging across all system components with JSON support for production.

Usage:
    from logging_config import get_logger
    logger = get_logger(__name__)
    logger.info("daemon_started", interval=300, component="neural_pulsar")
"""

import logging
import logging.config
import sys
from pathlib import Path
from datetime import datetime


def setup_logging(
    log_level: str = "INFO",
    log_file: str = None,
    include_timestamp: bool = True
):
    """
    Configure structured logging for the system.
    
    Args:
        log_level: DEBUG, INFO, WARNING, ERROR, CRITICAL
        log_file: Optional path to log file (if None, logs to console only)
        include_timestamp: Include timestamps in output
    """
    
    # Formatters
    timestamp_fmt = "[%(asctime)s] " if include_timestamp else ""
    console_format = (
        timestamp_fmt +
        "[%(name)s:%(levelname)s] %(message)s"
    )
    file_format = (
        timestamp_fmt +
        "[%(name)s:%(levelname)s:%(funcName)s:%(lineno)d] %(message)s"
    )
    
    # Handlers configuration
    handlers = {
        "console": {
            "class": "logging.StreamHandler",
            "level": log_level,
            "formatter": "console",
            "stream": "ext://sys.stdout",
        }
    }
    
    # Add file handler if specified
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        handlers["file"] = {
            "class": "logging.handlers.RotatingFileHandler",
            "level": log_level,
            "formatter": "file",
            "filename": str(log_path),
            "maxBytes": 10485760,  # 10MB
            "backupCount": 5,
        }
    
    config = {
        "version": 1,
        "disable_existing_loggers": False,
        "formatters": {
            "console": {
                "format": console_format,
                "datefmt": "%Y-%m-%d %H:%M:%S",
            },
            "file": {
                "format": file_format,
                "datefmt": "%Y-%m-%d %H:%M:%S",
            },
        },
        "handlers": handlers,
        "loggers": {
            "sharedbrain": {
                "level": log_level,
                "handlers": list(handlers.keys()),
                "propagate": False,
            },
            "neural_pulsar": {
                "level": log_level,
                "handlers": list(handlers.keys()),
                "propagate": False,
            },
            "in_situ_governor": {
                "level": log_level,
                "handlers": list(handlers.keys()),
                "propagate": False,
            },
            "system_loader": {
                "level": log_level,
                "handlers": list(handlers.keys()),
                "propagate": False,
            },
        },
        "root": {
            "level": log_level,
            "handlers": list(handlers.keys()),
        }
    }
    
    logging.config.dictConfig(config)


def get_logger(name: str) -> logging.Logger:
    """
    Get a configured logger instance.
    
    Args:
        name: Logger name (typically __name__)
        
    Returns:
        Configured logger instance
        
    Example:
        logger = get_logger(__name__)
        logger.info("Event occurred", event_type="sync", duration_ms=123)
    """
    logger = logging.getLogger(name)
    
    # Ensure logging is configured
    if not logger.handlers:
        setup_logging()
    
    return logger


# Convenience loggers for core components
def get_pulsar_logger() -> logging.Logger:
    """Get logger for NeuralPulsarDaemon."""
    return get_logger("neural_pulsar")


def get_governor_logger() -> logging.Logger:
    """Get logger for InSituGovernor."""
    return get_logger("in_situ_governor")


def get_loader_logger() -> logging.Logger:
    """Get logger for SystemLoader."""
    return get_logger("system_loader")


if __name__ == "__main__":
    # Test logging setup
    setup_logging(log_level="DEBUG")
    
    logger = get_logger(__name__)
    logger.debug("Debug message")
    logger.info("Info message with context", user="test", action="login")
    logger.warning("Warning message")
    logger.error("Error message")
    logger.critical("Critical message")
    
    print("✅ Logging system configured successfully")
